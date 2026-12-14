# Building a native Mac app with Oil and Crude

Pomodora is a working reference for an Apple silicon app with a desktop window, menu bar and optional floating panel. Start with a button that changes a value in two windows. That tiny exercise tests the compiler, linker, event loop, action routing and view ownership before artwork or packaging can obscure a problem.

## A brief to give an agent

> Build [app name] for [target macOS versions and architectures] with Oil, Crude and AppKit. Read the pinned Oil and Crude revisions and list what their Mac targets support. Prefer the supported Mac driver, and identify any project-specific adapter. Make a clickable native app bundle first. Report the exact command that builds it.
>
> Put [core behavior] in one testable Oil model. Inject time, files and other external inputs. Give the Crude controls stable keys, roles, actions and accessible names. Route the main window, menu bar, keyboard shortcuts and optional mini panel through those same actions. One click should cause one state change. Keep native window controls clear at minimum size and on Retina displays.
>
> Build each surface from the same state. Reconcile changes after sleep and relaunch, invalidate only visible content and avoid periodic work when idle. Test with disposable preferences. Exercise the actual AppKit windows, popovers, keyboard and accessibility controls, then inspect the results at multiple sizes. Measure CPU, physical memory, RSS and transient peaks separately from build time.
>
> For distribution, provide the app icon, signed drag-to-Applications disk image, signed updates and a reproducible release command. Keep signing material in the Mac Keychain. Verify the downloaded app and disk image with Gatekeeper, then upgrade a disposable older copy through the public feed. Report what worked, any unsupported platforms and how to reproduce the checks.

## Follow the code

| Step | Working example | What to check |
| --- | --- | --- |
| Pin the toolchain | [Bootstrap script](../Scripts/bootstrap.sh), [Oil revision](../Vendor/Crude/oil.lock), [Crude revision](../Vendor/Crude/revision) | Use the same revision locally and in clean builds. Confirm the SDK and architecture before compiling. |
| Check the model | [Oil.pack](../Oil.pack), [timer](../Sources/Oil/Timer.oil), [command-line tests](../Tests/test_engine.py) | Advance a synthetic clock through pause, expiry, a late wake and invalid saved state. |
| Describe controls | [Crude model and layout](../Sources/Oil/Interface.oil) | Use one set of keys, bounds, selected states, labels and allowed ranges. |
| Link AppKit | [Mac target](../Tools/MacTarget), [staging script](../Scripts/target.sh), [link command](../Scripts/link.sh) | Link a real object, open a bundle, handle a button and quit cleanly. |
| Present views | [Window](../Sources/Mac/Window.oil), [popover and panel](../Sources/Mac/Compact.oil), [events](../Sources/Mac/Events.oil) | Keep system traffic lights usable. Test status-item clicks, closing, reopening, keyboard focus and menu routing. |
| Persist changes | [Saved workspace](../Sources/Mac/Persistence.oil) | Commit the deadline and completion log together so reopening cannot record the same session twice. |
| Bound rendering costs | [Numerals](../Sources/Mac/Numerals.oil), [scenes](../Sources/Mac/Landscapes.oil), [scene stress test](../Tests/SceneStress.oil) | Keep visible artwork and small thumbnails. Switch every scene repeatedly and compare settled memory after each pass. |
| Exercise release behavior | [Native tests](../Tests/Native.oil), [upgrade test](../Tests/test_update.py), [release guide](Releasing.md) | Test the actual signed artifact. Keep the user's workspace separate from test data. |

## Where the Mac target fits

[Oil](https://nearbycoder.github.io/oil/) 0.4.1 supplies the seed, compiler sources and the `omac` project driver used by [the core build](../Scripts/core.sh). [Crude](https://nearbycoder.github.io/crude/) supplies the vendored surface, semantics and flex modules. The pinned Mac driver covers the model and command-line program. Pomodora adds a local target that emits an ARM64 Mach-O object and binds six public Objective-C runtime functions. Apple’s linker resolves AppKit, Sparkle and the system libraries. The native UI and event code live in Oil.

The target script stages changes under `.build` and leaves the upstream toolchain alone. The adapter depends on the pinned compiler’s relocation layout, register conventions and callback signatures. When adopting a newer compiler, check for supported object output and typed bindings first. If the project-local adapter is still needed, review those assumptions and rerun the native tests before changing the pin.

## What saved time

- **Separate the iteration loop from distribution.** The model tests run without signing. The native harness can render a real popover without notarizing a disk image on each edit.
- **Turn the timer into a deadline.** A single wakeup near the next displayed second serves every open view. Restoring a persisted deadline handles sleep and quitting during a session.
- **Measure changing graphics.** A static screenshot missed the cost of redrawing very large text. Caching 11 system glyph outlines per size substantially reduced the running footprint. Keep a native accessible value alongside custom drawing.
- **Generate previews from native views.** [The capture tool](../Tools/Showcase.oil) and [export script](../Scripts/showcase.sh) render the same scenes and controls that users see. The website tests check 54 combinations.
- **Optimize the slow phase.** On the reference Mac, linking and SDK discovery took about eight times as long as Oil compilation. Reusing audio and thumbnails saved seconds. See [timings and the measurement procedure](Performance.md).
