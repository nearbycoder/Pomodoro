#!/usr/bin/env python3
"""Sample wall time, CPU and physical memory with the macOS kernel counters.

For an already running copy, use --pid (observation only). With --app, create
a disposable copy with a distinct preferences domain and drive only its own
controls via System Events. The exercise requires Accessibility permission.
"""
import argparse
import ctypes as ct
import json
import os
from pathlib import Path
import plistlib
import statistics
import subprocess
import tempfile
import time
import uuid

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
LIBPROC = ct.CDLL("/usr/lib/libproc.dylib", use_errno=True)
TIMEBASE = (ct.c_uint32 * 2)()
ct.CDLL("/usr/lib/libSystem.B.dylib").mach_timebase_info(ct.byref(TIMEBASE))
TICK = TIMEBASE[0] / TIMEBASE[1] / 1e9
MIB = 1024 ** 2


class Usage(ct.Structure):
    # rusage_info_v4 from the macOS SDK's sys/resource.h
    _fields_ = [("uuid", ct.c_uint8 * 16)] + [(field, ct.c_uint64) for field in """
        user system idle_wakeups interrupt_wakeups pageins wired resident physical
        start exit child_user child_system child_idle child_interrupt child_pageins
        child_elapsed disk_read disk_write qos_default qos_maintenance qos_background
        qos_utility qos_legacy qos_initiated qos_interactive billed_time serviced_time
        logical_writes peak_physical instructions cycles billed_energy serviced_energy
        interval_peak runnable
    """.split()]


def usage(pid):
    data = Usage()
    if LIBPROC.proc_pid_rusage(pid, 4, ct.byref(data)):
        raise OSError(ct.get_errno(), "Could not sample Pomodora")
    return data


def sample(pid, label, seconds):
    marks = [(time.monotonic(), usage(pid))]
    for i in range(1, seconds + 1):
        time.sleep(max(0, marks[0][0] + i - time.monotonic()))
        marks.append((time.monotonic(), usage(pid)))
    elapsed = marks[-1][0] - marks[0][0]
    initial, last = marks[0][1], marks[-1][1]
    cpu = ((last.user - initial.user) + (last.system - initial.system)) * TICK
    def median(field):
        return statistics.median([getattr(s, field) for _, s in marks]) / MIB
    row = dict(name=label, seconds=round(elapsed, 3), cpu_pct=round(100 * cpu / elapsed, 3),
               cpu_ms=round(cpu * 1000, 2), footprint_mib=round(median("physical"), 2),
               rss_mib=round(median("resident"), 2), max_mib=round(max(s.physical for _, s in marks)/MIB, 2),
               since_launch_peak_mib=round(last.peak_physical/MIB, 2),
               read_bytes=last.disk_read - initial.disk_read, write_bytes=last.disk_write - initial.disk_write,
               interrupt_wakeups_s=round((last.interrupt_wakeups - initial.interrupt_wakeups)/elapsed, 2))
    print(json.dumps(row), flush=True)
    return row


def run(*args):
    return subprocess.check_output(args, text=True).strip()


def control(pid, command):
    # Keep all actions scoped to the exact benchmark process.
    return run("osascript", "-e", 'tell application "System Events"',
               "-e", f'set testApp to first application process whose unix id is {pid}',
               "-e", "tell testApp", "-e", command, "-e", "end tell", "-e", "end tell")


def duplicate(source, dest, identifier):
    run("ditto", str(source), dest)
    plist = dest / "Contents/Info.plist"
    info = plistlib.loads(plist.read_bytes())
    info["CFBundleIdentifier"] = identifier
    # A distinct name also prevents System Events from confusing the two
    # processes when a user has an active session in the installed app.
    for key in ("CFBundleName", "CFBundleDisplayName", "CFBundleExecutable"):
        info[key] = "PomodoraBench"
    executable = dest / "Contents/MacOS/Pomodora"
    executable.rename(executable.with_name("PomodoraBench"))
    plist.write_bytes(plistlib.dumps(info))
    # Only the outer signature changes. The app code, artwork and embedded
    # frameworks are identical. No debug logging or in-app sampling.
    run("codesign", "--force", "--sign", "-", dest)
    run("codesign", "--verify", "--deep", "--strict", dest)


def exercise(source, seconds, results):
    bundle = "io.github.nearbycoder.pomodora.metrics-" + uuid.uuid4().hex
    with tempfile.TemporaryDirectory(dir=ROOT / ".build") as tmp:
        app = Path(tmp) / "PomodoraBench.app"
        duplicate(source, app, bundle)
        launch = time.monotonic()
        proc = subprocess.Popen([app / "Contents/MacOS/PomodoraBench"])
        def measure(label):
            time.sleep(3)
            results.append(sample(proc.pid, label, seconds))
        def click(name):
            control(proc.pid, f'click (first button of window "Pomodora" whose description is "{name}")')
        def status_item():
            control(proc.pid, 'click menu bar item 1 of menu bar 2')
        try:
            time.sleep(.35)
            for _ in range(40):
                if proc.poll() is not None:
                    raise RuntimeError("App closed on launch")
                try:
                    if control(proc.pid, 'exists window "Pomodora"') == "true":
                        break
                except subprocess.CalledProcessError:
                    pass
                time.sleep(.1)
            else:
                raise RuntimeError("No accessible app window. Check System Events access.")
            print(f"Window detected by System Events after {time.monotonic()-launch:.3f}s", flush=True)
            measure("Idle window")
            click("Start")
            measure("Countdown")
            click("Pause")
            measure("Paused")
            click("Resume")
            click("Mini timer")
            measure("Floating mini")
            run("open", "-a", app)
            time.sleep(1)
            click("close button")
            measure("Menu bar only")
            status_item()
            measure("Popover open")
            status_item()
        finally:
            if proc.poll() is None:
                proc.terminate()
                proc.wait(timeout=10)
            subprocess.run(["defaults", "delete", bundle], stderr=subprocess.DEVNULL)


def scene_test(results):
    with tempfile.TemporaryDirectory(dir=ROOT / ".build") as tmp:
        contents = Path(tmp) / "SceneStress.app/Contents"
        binary = contents / "MacOS/SceneStress"
        binary.parent.mkdir(parents=True)
        run("Scripts/scenes.sh", contents / "Resources")
        obj = Path(tmp) / "main.o"
        run(".build/oil-appkit", "build", "--checked", "Vendor/Crude/surface.oil",
            "Vendor/Crude/semantics.oil", "Vendor/Crude/flex.oil", "Sources/Oil/Timer.oil",
            "Sources/Oil/Interface.oil", *sorted(Path("Sources/Mac").glob("*.oil")),
            "Tests/SceneStress.oil", "-o", obj)
        run("Scripts/link.sh", obj, binary)
        with subprocess.Popen([binary], stdout=subprocess.PIPE, text=True) as proc:
            for event in proc.stdout:
                reading = usage(proc.pid)
                row = dict(transitions=int(event), footprint_mib=round(reading.physical/MIB, 2),
                           rss_mib=round(reading.resident/MIB, 2),
                           since_launch_peak_mib=round(reading.peak_physical/MIB, 2))
                results.append(row)
                print(json.dumps(row), flush=True)
        if proc.returncode or not results or results[-1]["transitions"] != 180:
            raise RuntimeError("Scene exercise did not complete")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--app", type=Path)
    target.add_argument("--pid", type=int)
    target.add_argument("--scenes", action="store_true")
    parser.add_argument("--seconds", type=int, default=30)
    parser.add_argument("--json", type=Path, default=Path(".build/profile.json"))
    args = parser.parse_args()
    if args.seconds < 1:
        parser.error("Use a positive duration")
    rows = []
    try:
        if args.scenes:
            scene_test(rows)
        elif args.pid:
            rows.append(sample(args.pid, "Running app", args.seconds))
        else:
            exercise(args.app, args.seconds, rows)
    finally:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(rows, indent=2) + "\n")


if __name__ == "__main__":
    main()
