# Security

**Found a weakness?** Please tell it in private: on GitHub, under **Security**, then **Report a vulnerability**. Do not open a public issue for it.
Only the newest version gets fixes.

## Good to know

- **Your update key is the most valuable thing here.** Whoever has the private key in `~/.bone/keys` can put code into your app on every phone. Never commit it, and keep a copy
  in a safe place.
- **An update is taken only when it was signed with your key,** for this app, with a higher number than before and the right SHA-256. It is checked again before each start.
- **Sign what you publish with your own Android key.** `tools/android.sh` uses a test key that it makes itself, unless you set `BONE_KEY` and `BONE_KEY_PASS`.
- **Outside help:** `tools/get-blood.sh` fetches Blood and compares its SHA-256. An app that takes updates also has the interpreter [wasm3](https://github.com/wasm3/wasm3) in it.

A way to make an app take an update that its maker did not sign is exactly what to report.
