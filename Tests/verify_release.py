"""Validate a public release using only its archives and the public key."""
import argparse
import base64
import hashlib
import os
from pathlib import Path
import plistlib
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
PLIST = plistlib.loads((ROOT / "Resources/Info.plist").read_bytes())
NS = "{http://www.andymatuschak.org/xml-namespaces/sparkle}"
VERSION = PLIST["CFBundleShortVersionString"]
PUBLIC_KEY = PLIST["SUPublicEDKey"]


def require(passed, message):
    if not passed:
        raise ValueError(message)


def verify_signature(path, signature, length):
    require(len(base64.b64decode(PUBLIC_KEY, validate=True)) == 32, "Invalid public key")
    require(len(base64.b64decode(signature, validate=True)) == 64, "Invalid Ed25519 signature")
    # Node's built-in crypto module verifies Sparkle signatures independently
    # of the Mac and Keychain used for signing. Ed25519 SubjectPublicKeyInfo.
    subprocess.run(["node", "-e", """
        const crypto = require('node:crypto');
        const [path, pub, sig, len] = process.argv.slice(1);
        const data = require('node:fs').readFileSync(path).subarray(0, Number(len));
        const key = Buffer.concat([Buffer.from('302a300506032b6570032100','hex'), Buffer.from(pub,'base64')]);
        const valid = crypto.verify(null, data, {key, format:'der', type:'spki'}, Buffer.from(sig,'base64'));
        if (!valid) throw Error('Invalid signature for '+path);
    """, path, PUBLIC_KEY, signature, str(length)], check=True)


def signed_item(feed):
    content = feed.read_bytes()
    signed, sep, tail = content.rpartition(b"<!-- sparkle-signatures:\n")
    require(sep and tail.strip().endswith(b"-->"), "Missing feed signature")
    metadata = dict(row.split(": ", 1) for row in tail.decode().splitlines() if ": " in row)
    require(int(metadata["length"]) == len(signed), "Wrong feed length")
    verify_signature(feed, metadata["edSignature"], len(signed))
    channel = ET.fromstring(signed).find("channel")
    require(channel.findtext(NS+"bundleIdentifier") == PLIST["CFBundleIdentifier"], "Unexpected bundle ID")
    require(len(channel.findall("item")) == 1, "Expected one stable release")
    return channel.find("item")


def check_advance(item, version, build):
    """Sparkle uses the internal build number even when the public tag changes."""
    def parts(value):
        require(re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", value), "Use a three-part version")
        return tuple(map(int, value.split(".")))

    previous_version = item.findtext(NS + "shortVersionString")
    previous_build = item.findtext(NS + "version")
    require(parts(version) > parts(previous_version),
            "Increase CFBundleShortVersionString beyond " + previous_version)
    require(int(build) > int(previous_build), "Increase CFBundleVersion beyond " + previous_build)


def verify_feed(folder):
    dmg = folder / "Pomodora.dmg"
    require(re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", VERSION), "Use a three-part version")
    item = signed_item(folder / "appcast.xml")
    for tag, expected in [
        ("version", PLIST["CFBundleVersion"]), ("shortVersionString", VERSION),
        ("minimumSystemVersion", PLIST["LSMinimumSystemVersion"]), ("hardwareRequirements", "arm64")
    ]:
        require(item.findtext(NS+tag) == expected, "Mismatched " + tag)
    enclosure = item.find("enclosure")
    prefix = "https://github.com/nearbycoder/Pomodoro/releases/download/v"
    require(enclosure.get("url") == prefix + VERSION + "/Pomodora.dmg", "Unexpected update URL")
    size = dmg.stat().st_size
    require(size == int(enclosure.get("length")), "Wrong disk image length")
    verify_signature(dmg, enclosure.get(NS+"edSignature"), size)
    print("Verified the feed, version, bundle ID, hardware and both Ed25519 signatures")


def run(*command):
    subprocess.run(command, check=True)


def verify_disk(folder):
    dmg = folder / "Pomodora.dmg"
    run("hdiutil", "verify", "-quiet", dmg)
    run("codesign", "--verify", "--strict", "--verbose=1", dmg)
    run("xcrun", "stapler", "validate", dmg)
    run("spctl", "--assess", "--type", "open", "--context", "context:primary-signature", "-vv", dmg)
    with tempfile.TemporaryDirectory() as tmp:
        mount = Path(tmp) / "volume"
        run("hdiutil", "attach", "-quiet", "-readonly", "-nobrowse", "-noautoopen", "-mountpoint", mount, dmg)
        try:
            require(os.readlink(mount / "Applications") == "/Applications", "Invalid Applications link")
            for name in (".DS_Store", ".background.tiff", ".VolumeIcon.icns"):
                require((mount / name).is_file(), "Missing Finder design asset " + name)
            app = mount / "Pomodora.app"
            require(plistlib.loads((app / "Contents/Info.plist").read_bytes()) == PLIST, "Installer and source versions differ")
            run("codesign", "--verify", "--strict", "--deep", "--verbose=1", app)
            run("xcrun", "stapler", "validate", app)
            run("spctl", "--assess", "--type", "execute", "-vv", app)
            require(len(list((app / "Contents/Resources").glob("*-thumb.png"))) == 18, "Missing scenes")
        finally:
            run("hdiutil", "detach", mount)
    print("Verified Finder, Developer ID and Apple notarization")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", nargs="?", default="dist", type=Path)
    parser.add_argument("--feed-only", action="store_true")
    parser.add_argument("--previous", type=Path, help="Require an upgrade from this signed appcast")
    args = parser.parse_args()
    if args.previous is not None:
        check_advance(signed_item(args.previous), VERSION, PLIST["CFBundleVersion"])
    verify_feed(args.folder)
    if not args.feed_only:
        sums = "".join(hashlib.sha256((args.folder / name).read_bytes()).hexdigest()
                       + "  " + name + "\n" for name in ["Pomodora.dmg", "appcast.xml"])
        require((args.folder / "SHA256SUMS").read_text() == sums, "Unexpected checksums")
        verify_disk(args.folder)


if __name__ == "__main__":
    try:
        main()
    except ValueError as error:
        raise SystemExit(f"Release verification failed. {error}") from None
