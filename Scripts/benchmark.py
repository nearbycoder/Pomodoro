#!/usr/bin/env python3
"""Time real Apple silicon builds. Every compiler run gets a fresh output."""
from pathlib import Path
import argparse
import json
import os
import statistics
import subprocess
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("-n", "--runs", type=int, default=11)
options = parser.parse_args()
if options.runs < 1:
    parser.error("Use at least one run")
subprocess.run(["Scripts/bootstrap.sh"], check=True)
sources = ["Vendor/Crude/surface.oil", "Vendor/Crude/semantics.oil",
           "Vendor/Crude/flex.oil", "Sources/Oil/Timer.oil",
           "Sources/Oil/Interface.oil", *sorted(Path("Sources/Mac").glob("*.oil")),
           "Sources/App.oil"]
results = {}
platform = subprocess.check_output(["sysctl", "-n", "machdep.cpu.brand_string"], text=True).strip()
print(f"{platform}, {options.runs} measured runs after one warm-up")


def measure(key, command):
    start = time.perf_counter_ns()
    subprocess.run(command, stdout=subprocess.DEVNULL, check=True)
    duration = (time.perf_counter_ns() - start) / 1e6
    if run:
        results.setdefault(key, []).append(duration)
    return duration


with tempfile.TemporaryDirectory(dir=".build") as tmp:
    for run in range(options.runs + 1):
        output = Path(tmp) / str(run)
        output.mkdir()
        obj = output / "main.o"
        measure("omac core", [".build/omac", "build", ".", "--checked", "-o", output / "core"])
        measure("GUI check", [".build/oil-appkit", "check", "--json", "--all", "--checked", *sources])
        comp = measure("GUI compile", [".build/oil-appkit", "build", "--checked", *sources, "-o", obj])
        link = measure("Mac link", ["Scripts/link.sh", obj, output / "Pomodora",
                       "-F.build/deps/sparkle", "-needed_framework", "Sparkle",
                       "-rpath", "@executable_path/../Frameworks"])
        if run:
            results.setdefault("compile and link", []).append(comp + link)
for name, times in results.items():
    print(f"{name:17s} {statistics.median(times):7.2f} ms median ({min(times):.2f}–{max(times):.2f} ms)")
Path(".build/benchmark.json").write_text(json.dumps({"cpu": platform, "ms": results}, indent=2))
