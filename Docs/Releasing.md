# Publishing the next Pomodora version

The [website](https://nearbycoder.github.io/Pomodoro/) always links to the [latest stable disk image](https://github.com/nearbycoder/Pomodoro/releases/latest/download/Pomodora.dmg). The app uses the [signed update feed](https://github.com/nearbycoder/Pomodoro/releases/latest/download/appcast.xml) attached to that same release. The feed points to the versioned disk image, so a download started during a later release still gets the matching bytes.

## On the signing Mac

Use an Apple silicon Mac with Xcode 26 or later, the macOS SDK, Git, Python 3, Node.js and the GitHub CLI. Run the native tests from a logged-in desktop session. The initial build fetches pinned Oil and Sparkle dependencies. Packaging installs the Finder disk image tools into a local virtual environment.

- The login Keychain needs the Developer ID Application identity and its private key. The signing script selects a single available identity. If several are available, set `SIGN_IDENTITY` to the desired Developer ID Application certificate fingerprint.
- Supply the name of the existing notarytool Keychain profile through `NOTARY_PROFILE` in the local shell.
- Sparkle’s private signing key stays in the Keychain under the account `io.github.nearbycoder.pomodora`. The feed script checks its public key against `SUPublicEDKey` in [Info.plist](../Resources/Info.plist). Preserve this key across machines and releases. Generating an unrelated key would prevent installed copies from trusting new updates.
- Git and the GitHub CLI need write access to `nearbycoder/Pomodoro`. Signing credentials, private keys and notary submissions stay off the repository and CI runner.

## Build and publish

1. On `main`, increase both `CFBundleShortVersionString` and `CFBundleVersion` in [Info.plist](../Resources/Info.plist). For example, 1.0.0 and 10000 can advance to 1.0.1 and 10001. Write the changes in [the release notes](../Release/notes.txt). Commit the release sources.
2. Run the following commands from the project root in the same shell. Replace the example profile name with the local Keychain profile name.

   ```sh
   export NOTARY_PROFILE="your-existing-profile-name"
   Scripts/package.sh
   Scripts/publish.sh
   ```

3. Check [the release workflow](https://github.com/nearbycoder/Pomodoro/actions/workflows/release.yml). After it passes, confirm the [latest release](https://github.com/nearbycoder/Pomodoro/releases/latest) lists the intended version, then run the live upgrade test below.

### What the commands do

[Packaging](../Scripts/package.sh) tests the app, builds it, signs Sparkle’s nested components and the app, submits the app to Apple, and staples the accepted ticket. It renders a Finder background, creates the Applications link, signs and notarizes the disk image, generates the signed feed and checksums, and tests an upgrade over loopback. Release output lives in `dist/`.

[Publishing](../Scripts/publish.sh) requires a clean working tree on `main`. It compares both version numbers with the signed live feed, checks the disk image, pushes the commit, uploads a draft with the three release assets and pushes the matching annotated version tag.

[GitHub Actions](../.github/workflows/release.yml) checks the draft against the tag commit. It verifies both Ed25519 signatures, version ordering, the target URL, file digests and the mounted app. It also checks Developer ID, notarization tickets and Gatekeeper. Only after these checks pass does it publish the draft and advance the stable download and update URLs. Source commits alone leave the current installer in place.

If a workflow fails, inspect the job log and draft before retrying. Preserve public tags and published assets. A correction to a version that users have already installed needs higher public and internal versions.

## Test the public upgrade

Run from the signing checkout that still contains the released app in `dist/Pomodora.app`.

```sh
python3 -B Tests/test_update.py --live
```

The test signs a disposable app with a lower build number and requests a background update through the bundled Sparkle framework. It waits for download and extraction, quits the temporary copy, then verifies the resulting code signature and compares the new executable with the release build. It never starts the timer or loads the user's workspace.

In normal use, automatic checks and downloads are enabled by default. The configured check interval is one hour. Sparkle stages a verified update for installation when the app quits. Closing a window leaves the menu bar running. Use **Pomodora → Check for Updates…** to check immediately or **⌘Q** to quit. Users can change automatic updates in Settings.

## Publish the website

The [Pages workflow](../.github/workflows/pages.yml) deploys only [Site](../Site) when the website changes on `main`. To redeploy the existing main branch, run `Scripts/pages.sh`. Release downloads live on GitHub Releases, so a new app version needs no website edit.

To regenerate the gallery after UI or artwork changes, build the app first, install the `cwebp` command and run `Scripts/showcase.sh`. To test the static site with Chrome installed, use the same browser tests locally and after deployment.

```sh
npm install --prefix .build/site playwright@1.66.0
NODE_PATH="$PWD/.build/site/node_modules" node Tests/site.cjs
NODE_PATH="$PWD/.build/site/node_modules" node Tests/site.cjs https://nearbycoder.github.io/Pomodoro/
```

See [download verification](Verify.md) for the checks a user can run independently.
