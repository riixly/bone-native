# Contributing to Bone Native

Bug reports, ideas and pull requests are welcome, also small ones such as a typo.

## Report a bug

[Open an issue](https://github.com/tuancookiez-hub/bone-native/issues) with what you did, what you expected and what happened instead. Please add:

- what `bone version` and `bone doctor` say
- iPhone or Android, a real phone or a simulator, and its version
- the smallest `app.blood` that shows it

Take passwords, keys and private things out of logs and screenshots first.

Found a security hole? Not in an issue, please: see [SECURITY.md](SECURITY.md).

## Before a big change

Open an issue first, so that we agree on it before you spend your time. Small fixes can come straight as a pull request.

**Good places to help:** trying it on real phones. It has run on one iPhone and on no real Android phone. The README lists [what is not there yet](README.md#not-yet).

## Build it

You need Blood, Clang and Python 3.9 or later. `bin/bone doctor` says what is missing, and `bash tools/get-blood.sh` fetches the right Blood on Linux and Macs. No phone is needed
for the tests.

```sh
bin/bone doctor
bin/bone test examples/hello           # the framework's tests and those of this app
bin/bone test examples/parts           # the example that uses the most
bin/bone build android examples/hello  # needs the Android SDK and NDK
bin/bone build ios examples/hello      # needs a Mac with Xcode
```

Cannot build for one of the phones? GitHub builds for both when you open a pull request.

## Where things are

| | |
|---|---|
| `bone` | the framework. `*_tests.blood` are its tests |
| `droid`, `entry` | where an app begins, on Android and on the iPhone |
| `ota` | updates without a store |
| `examples` | small apps, one for each kind of thing |
| `tools` | the command `bone`, and what builds the apps |
| `bench` | how size and speed were measured |

## Rules

- **Pure Blood.** An app needs no Swift, Java, Kotlin or JavaScript file.
- **An app pays only for what it uses.** A feature that needs a permission or a library is switched on by a key in `Info.plist`.
- **Both phones,** or say in the README which one is missing.
- After adding a call to `kit.blood` or `java.blood`, run `python tools/names.py` and commit what it writes.
- No number without a measurement. Say on what it was measured, and call a simulator a simulator.

## Before you send it

- [ ] `bin/bone test` passes for the examples you touched.
- [ ] `git status` shows only files you meant to change.
- [ ] What users will notice is in [CHANGELOG.md](CHANGELOG.md).
- [ ] The pull request does one thing, and says what changed, why, and how you tried it.

By contributing, you agree that your work is shared under this project's licence, the [MIT License](LICENSE).
