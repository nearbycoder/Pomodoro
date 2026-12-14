# Pomodora

[![Pomodora on macOS with the Sunset Lookout scene](Site/assets/social.jpg)](https://nearbycoder.github.io/Pomodoro/)

**[Download for Mac](https://github.com/nearbycoder/Pomodoro/releases/latest/download/Pomodora.dmg)** · [Explore all 18 scenes](https://nearbycoder.github.io/Pomodoro/) · [Verify the download](Docs/Verify.md) · [Releases](https://github.com/nearbycoder/Pomodoro/releases)

A native Pomodoro timer for Apple silicon Macs running macOS 13 or later. Open the signed and notarized disk image, drag Pomodora into Applications, then launch it from there.

## One timer, three views

The desktop window, menu bar popover and floating mini timer share a single countdown. Click the menu bar timer for the compact controls, or right-click for the command menu. Closing the window leaves the timer in your menu bar. Quit with ⌘Q.

- Start with 25 minutes of focus, a 5-minute break and a 15-minute long break every four completed sessions. Change lengths and automatic starts in Settings.
- Pick a scene, follow the timer mode or shuffle through 18 illustrations without repeating. Choose a scene from the photo button in either the window or the menu bar.
- Add a focus task, play rain, waves or brown noise, and see the last seven days of completed work.
- Tasks, preferences and history stay on the Mac. Sparkle checks GitHub for signed updates and installs them on quit. You can switch this off in Settings.

| Shortcut | Action |
| --- | --- |
| Space | Start, pause or resume in the main window |
| ⌘1, ⌘2, ⌘3 | Focus, short break or long break |
| ⌘R, ⌘→ | Reset or skip |
| ⌘T, ⌘B | Name a task or choose a scene |
| ⌘Y, ⌘, | Open history or settings |
| ⇧⌘M, ⌘0 | Toggle the mini timer or show the main window |

## Built with Oil

<a href="https://nearbycoder.github.io/oil/"><img alt="Oil language" src="Site/assets/oil.svg" width="48"></a>

[Oil](https://nearbycoder.github.io/oil/) 0.4.1 compiles the timer, native UI, sound generator and installer artwork. [Crude](https://nearbycoder.github.io/crude/) supplies the control tree, semantic actions, ranges and flex layout. A project-local extension to Oil's Mac target emits a Mach-O object for Apple's linker. Native AppKit presents the windows, menus and controls.

## Build on a Mac

Use an Apple silicon Mac with Xcode 26 or later, the selected macOS SDK, Python 3, Git and curl. The scripts fetch the pinned Oil revision and Sparkle archive and check their hashes. An ordinary local build uses ad hoc signing.

```sh
git clone https://github.com/nearbycoder/Pomodoro.git
cd Pomodoro
Scripts/test.sh
Scripts/build.sh
open dist/Pomodora.app
```

`Scripts/installer.sh` makes a local drag-and-drop image. For a public release, the maintainer commits the versioned sources and runs `Scripts/package.sh` followed by `Scripts/publish.sh` on the signing Mac. GitHub verifies the signed installer and update feed before publishing. See [the release guide](Docs/Releasing.md) for the prerequisites and upgrade test.

## Performance

On an Apple M5 Max, version 1.0.0 compiled and linked in 94 ms. A complete repeat build took 2.07 seconds. During a 30-second countdown the app used a median 53.8 MiB of physical memory and averaged 0.86% of one core. The process briefly peaked at 282.3 MiB across the full exercise. [See the measurements, limitations and reproduction commands](Docs/Performance.md).

## Project guide

- [Build a native Mac app with Oil and Crude, including a reusable agent brief](Docs/MacApp.md)
- [Oil timer and Crude interface](Sources/Oil) · [Native AppKit adapter](Sources/Mac) · [Mac target](Tools/MacTarget)
- [Benchmarks](Scripts/benchmark.py) · [Runtime measurements](Scripts/profile.py) · [End-to-end upgrade test](Tests/test_update.py)
- [Artwork and generation prompts](Docs/Artwork.md) · [Release workflow](.github/workflows/release.yml)
- [Crude license](Vendor/Crude/LICENSE) · [Oil license](Vendor/Oil-LICENSE) · [Sparkle license](Vendor/Sparkle-LICENSE)

The app uses [Sparkle](https://sparkle-project.org/) for updates. The website includes the official Oil artwork and locally hosted DM Sans and Instrument Serif fonts with their licenses in [Site/assets](Site/assets).
