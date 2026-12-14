"""Run a real, unattended Sparkle update against a signed local disk image.

Use --live to test the published GitHub download. Both modes use an isolated
copy of the older app, and require a locally installed Developer ID.
"""
import argparse
import http.server
import os
import plistlib
import shutil
import subprocess
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--live", action="store_true")
parser.add_argument("--release", type=Path, default=ROOT / "dist")
args = parser.parse_args()


def run(*command):
    subprocess.run(command, check=True)


def stage_update(work, feed_url):
    app = work / "Pomodora.app"
    run("ditto", "dist/Pomodora.app", app)
    plist = app / "Contents/Info.plist"
    config = plistlib.loads(plist.read_bytes())
    target = config["CFBundleVersion"]
    config["CFBundleVersion"] = str(int(target) - 1)
    config["CFBundleShortVersionString"] = "0.9.9"
    config["SUFeedURL"] = feed_url or config["SUFeedURL"]
    if feed_url:
        config["NSAppTransportSecurity"] = {"NSAllowsLocalNetworking": True}
    plist.write_bytes(plistlib.dumps(config))
    binary = app / "Contents/MacOS/Pomodora"
    binary.unlink()
    obj = work / "test.o"
    run(".build/oil-appkit", "build", "--checked", "Vendor/Crude/surface.oil",
        "Sources/Oil/Timer.oil", "Sources/Mac/Cocoa.oil", "Tests/Update.oil", "-o", obj)
    run("Scripts/link.sh", obj, binary, "-F.build/deps/sparkle", "-needed_framework",
        "Sparkle", "-rpath", "@executable_path/../Frameworks")
    run("Scripts/sign.sh", app)
    subprocess.run([binary], check=True, timeout=120)
    until = time.monotonic() + 40
    while time.monotonic() < until:
        if plist.is_file() and plistlib.loads(plist.read_bytes())["CFBundleVersion"] == target:
            break
        time.sleep(0.25)
    else:
        raise RuntimeError("Sparkle did not replace the test application")
    run("codesign", "--verify", "--deep", "--strict", app)
    run("cmp", "dist/Pomodora.app/Contents/MacOS/Pomodora", binary)
    print(f"Installed and verified build {target} on quit")


class Updates(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        name = self.path.split("?")[0]
        if name not in ("/Pomodora.dmg", "/appcast.xml"):
            self.send_error(404)
            return
        with (self.server.assets / name[1:]).open("rb") as data:
            self.send_response(200)
            self.send_header("Content-Length", str(os.fstat(data.fileno()).st_size))
            self.send_header("Content-Type", "text/xml" if name.endswith(".xml")
                             else "application/octet-stream")
            self.end_headers()
            shutil.copyfileobj(data, self.wfile)


with tempfile.TemporaryDirectory(dir=ROOT / ".build") as folder:
    work = Path(folder)
    if args.live:
        stage_update(work, None)
    else:
        with http.server.ThreadingHTTPServer(("127.0.0.1", 0), Updates) as server:
            server.assets = work
            prefix = f"http://127.0.0.1:{server.server_port}/"
            os.link(args.release / "Pomodora.dmg", work / "Pomodora.dmg")
            feed = (args.release / "appcast.xml").read_text()
            old = feed.split('<enclosure url="', 1)[1].split('"', 1)[0]
            feed = feed.split("<!-- sparkle-signatures:")[0].replace(old, prefix + "Pomodora.dmg")
            (work / "appcast.xml").write_text(feed)
            run(".build/deps/sparkle/bin/sign_update", "--account", "io.github.nearbycoder.pomodora",
                work / "appcast.xml")
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                stage_update(work, prefix + "appcast.xml")
            finally:
                server.shutdown()
