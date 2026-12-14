# How fast is Pomodora?

On an Apple M5 Max with 128 GiB of RAM, macOS 27.3 and Xcode 27.2, the [1.0.0 release](https://github.com/nearbycoder/Pomodoro/releases/tag/v1.0.0) compiled and linked in **94 ms**. A repeat build of the complete local app took **2.07 seconds**. A running countdown used **53.8 MiB** of physical memory and **0.86% of one CPU core** on average.

[Download the measurements](Benchmarks-1.0.0.json) to inspect individual compile times, sampled memory, disk I/O, interrupt wakeups and scene changes. These results describe one Mac and one workload. Display scale, visible windows, audio, other processes and network speed can change the results.

## Time to build

Each of 15 measured passes wrote new output files after one warm-up. The Oil GUI compilation includes checked code generation for the Crude sources, the timer and the native interface. Linking includes the SDK lookups and Apple’s linker. The check and core rows are separate operations. The combined row uses paired samples.

| Operation | Median | Range |
| --- | ---: | ---: |
| Build the timer and Crude model with omac | 9.01 ms | 8.64–9.45 ms |
| Check the desktop app | 9.92 ms | 9.72–10.35 ms |
| Compile the desktop app into an ARM64 object | 10.13 ms | 9.78–10.57 ms |
| Link the executable | 84.05 ms | 81.14–86.55 ms |
| Compile and link together | **94.16 ms** | **91.08–96.89 ms** |

In a fresh checkout, fetching and preparing Oil and Sparkle took **6.31 s**. The first local build took **5.14 s** including the app icon, scene thumbnails, generated sound loops, framework, bundle and ad hoc signature. Together they took **11.45 s** from checkout to an app ready to open. Reusing the thumbnails and audio reduced the local build to **2.07 s**. The test suite took **4.18 s** separately.

### Public release

| Timed stage | Wall time |
| --- | ---: |
| Build and Developer ID sign with cached assets | 4.48 s |
| Submit the app to Apple, wait, staple and assess | 43.73 s |
| Create, sign and verify the disk image | 21.52 s |
| Submit the disk image to Apple, wait, staple and assess | 46.99 s |
| Generate the signed update feed and checksums | 6.36 s |
| Sum of these stages | **123.08 s** |

The packaging stages were timed individually on the release build. Apple’s two requests accounted for about 91 seconds. Their timing varies. Tests, the end-to-end upgrade, the GitHub upload and publication are additional steps.

## Memory and CPU

| View | Median footprint | Median RSS | Mean CPU | Interrupt wakeups/s |
| --- | ---: | ---: | ---: | ---: |
| Idle window | 43.42 MiB | 120.75 MiB | 0.019% | 0.47 |
| Countdown | 53.77 MiB | 111.80 MiB | 0.858% | 7.70 |
| Paused | 51.86 MiB | 109.61 MiB | 0.011% | 0.70 |
| Floating mini timer | 64.74 MiB | 111.11 MiB | 0.904% | 6.77 |
| Menu bar alone | 53.67 MiB | 111.81 MiB | 0.785% | 6.93 |
| Open menu bar popover | 66.67 MiB | 121.95 MiB | 0.841% | 10.47 |

The profiler read the macOS kernel’s `proc_pid_rusage` counters for the app process. The test ran the six views in sequence with sound off. It allowed three seconds to settle, then sampled once per second for 30 seconds in each view. The mini timer and both menu bar measurements used an active countdown. Each CPU value is the change in user and system CPU time divided by elapsed wall time. One fully occupied core would read 100%.

**Footprint** is the physical memory macOS charges to the process. **RSS** measures resident pages, including shared mappings. They overlap and should never be added. The measurements exclude WindowServer, updater helpers and the profiler. The profiler uses a disposable copy with its own preferences and an ad hoc outer signature. It uses the same app code, resources and framework. A separate 30-second observation of the installed, notarized app while idle measured 39.55 MiB and 0.011% CPU.

**Peak memory was higher.** The process reached a transient high of **282.33 MiB** across the six views, including UI transitions. The highest one-second sample in a settled interval was 69.69 MiB. The kernel reported zero bytes read and written to disk by the app during all six measured intervals. Launch, preference changes, history writes and update downloads happen outside those intervals.

## Where the memory went

Drawing large countdown text repeatedly had a surprising cost in the desktop window. A separate five-second rendering experiment measured 222.29 MiB with the initial text path and 41.24 MiB with cached system glyph outlines. [Numerals.oil](../Sources/Mac/Numerals.oil) asks TextKit for the digits and colon once per size. AppKit draws the cached outlines, while an accessible text field still exposes the value. The app also skips hidden countdowns and stops scheduling clock ticks when paused.

The scene exercise rendered all 18 illustrations ten times. It waited 120 ms per scene and 2.5 seconds after each pass. Settled footprint was 55.38 MiB after 18 changes and 55.70 MiB after 180, a difference of 0.32 MiB. The high-water mark in this separate run was 276.55 MiB. This is useful evidence against a large per-scene leak over that interval. Longer sessions and different display scales merit separate testing.

## Reproduce

Run from the repository root in a logged-in Mac session. The automated view exercise needs Accessibility access for System Events. The last command below is an observation-only alternative when one copy of Pomodora is running.

```sh
Scripts/build.sh
python3 -B Scripts/benchmark.py -n 15
python3 -B Scripts/profile.py --app dist/Pomodora.app --seconds 30 --json .build/views.json
python3 -B Scripts/profile.py --scenes --json .build/scenes.json
python3 -B Scripts/profile.py --pid "$(pgrep -x Pomodora)" --seconds 30
```

For independent wall times, run `/usr/bin/time -p Scripts/bootstrap.sh` and then `/usr/bin/time -p Scripts/build.sh` twice in a new checkout. The first command includes dependency downloads. A new checkout can still benefit from the system’s filesystem caches.
