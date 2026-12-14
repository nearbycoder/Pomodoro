# Verify a Pomodora download

Get the disk image from the [official release](https://github.com/nearbycoder/Pomodoro/releases/latest). Both the disk image and the app inside carry a Developer ID signature and a stapled Apple notarization ticket. macOS can check these before you launch the app.

## Check the disk image

If you saved the file in Downloads, these Terminal commands verify the signature and ask Gatekeeper to assess the installer. Adjust the filename if your browser renamed it.

```sh
cd ~/Downloads
codesign --verify --strict --verbose=2 Pomodora.dmg
spctl --assess --type open --context context:primary-signature -vv Pomodora.dmg
```

Look for `accepted` and `source=Notarized Developer ID`. The signing team ID for this release is `4F2YLTHL8T`.

To check the downloaded bytes, run `shasum -a 256 Pomodora.dmg` and compare the full result with the digest next to **Pomodora.dmg** in the matching GitHub release. The release also contains a `SHA256SUMS` file. A matching checksum confirms that the files agree. The code signature identifies the publisher.

## Check the installed app

After dragging Pomodora into Applications, you can check it before first launch.

```sh
codesign --verify --strict --deep --verbose=2 /Applications/Pomodora.app
spctl --assess --type execute -vv /Applications/Pomodora.app
```

## What a warning means

- **Chrome shows “Unverified download”**. [Google documents this label](https://support.google.com/chrome/answer/6261569?hl=en) for downloads made while Safe Browsing is off. You can turn on Standard or Enhanced protection in Chrome’s Privacy and security settings and download the file again.
- **macOS asks whether you meant to open an app downloaded from the Internet**. [Apple describes this first-launch confirmation](https://support.apple.com/en-us/102445) for apps from identified developers.
- **macOS cannot verify the developer, reports damage or malware, or a check fails**. Leave the file unopened. Check the exact release and filename, keep security protections enabled and [report the warning](https://github.com/nearbycoder/Pomodoro/issues) with your macOS version and the message. Remove personal information from screenshots and paths.
