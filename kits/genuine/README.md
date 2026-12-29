# genuine

A proof for your server that it speaks with your real app on a real phone, and not with a changed copy or a script: Apple's App Attest, and Google's Play Integrity.

> **The check itself belongs on a server of yours.** The app only fetches the proof and carries it there. Nothing in the app can say "I am genuine": a changed app
> would say so too. Without a server this kit is of no use.

    bone add github:tuancookiez-hub/bone-native/kits/genuine@vX.Y.Z

## Permissions, and why

The person is asked for nothing.

- **iPhone:** the entitlement `com.apple.developer.devicecheck.appattest-environment` comes with the kit; in your account at Apple switch on "App Attest" for the id of your app.
- **Android:** Google's library `com.google.android.play:integrity` with all that it needs, each file with its SHA-256 in `libraries.lock`. In the Play Console link your
  app to a project at Google Cloud, under "App integrity". Google allows a limited number of proofs a day.

What leaves the phone: the iPhone asks Apple's server once for each new key, and Android asks Google for each proof. To your server only you send something.

## A whole sample

`https://example.com` stands for your server: put yours there. It needs two addresses here. One gives a new challenge as a plain text, the other checks a proof.

```blood
namespace app

/// `step`: 0 nothing, 1 asks for a challenge, 2 the phone makes the proof, 3 the server checks it.
pub struct State { step: i32 = 0, said: str = "", key: str = "", body: str = "" }

pub enum Msg { Begin, Challenge(bool, str), Genuine(genuine.News), Checked(bool) }

pub fn on(mut s: State, move msg: Msg, mut cmds: bone.Cmds<Msg>) {
    match move msg {
        .Begin => s.step = 1
        .Challenge(ok, text) => {
            s.step = if ok { 2 } else { 0 }
            if ok { genuine.prove(mut cmds, text) } else { s.said = "The server does not answer" }
        }
        .Genuine(.Proof { kind, key, proof }) => {
            s.key = if kind == .AppleKey { key.clone() } else { "" }
            s.body = "{\"kind\":${bone.quoted(genuine.word_of(kind))},\"key\":${bone.quoted(key)},\"proof\":${bone.quoted(proof)}}"
            s.step = 3
        }
        .Genuine(.Failed { why, again }) => {
            s.step = 0
            s.said = if again { "Try it later: $why" } else { why.clone() }
        }
        .Checked(ok) => {
            s.step = 0
            s.said = if ok { "The server trusts this app" } else { "The server does not trust it" }
            if ok && s.key.len() > 0 { genuine.accepted(mut cmds, s.key) }
            if !ok { genuine.forget(mut cmds) }
        }
    }
}

pub fn draw(s: State, mut v: bone.View<Msg>) {
    genuine.on_news(mut v) { move n => .Genuine(n) }
    if s.step == 1 { v.fetch("challenge", bone.Request { url: "https://example.com/challenge" }) { move r => .Challenge(r.ok, r.body.clone()) } }
    if s.step == 3 {
        v.fetch("check", bone.Request { url: "https://example.com/check", method: "POST", body: s.body.clone(), headers: [("Content-Type", "application/json")] }) { move r => .Checked(r.ok) }
    }
    v.col("page", bone.Style { flex: 1.0, gap: 16.0, padding: 40.0, justify: .Center }) { mut v =>
        v.text("said", if s.step > 0 { "One moment" } else { s.said.clone() }, bone.Style {})
        v.button("begin", "Sign in", .Begin, bone.Style { padding: 12.0 })
    }
}

/// This app is silent.
pub struct Sound {}
pub fn Sound.new() -> Sound { Sound {} }
pub fn Sound.step(mut s: Sound, knobs: [f32; 64]) -> (f32, f32) { (0.0, 0.0) }
```

| Call | |
| --- | --- |
| `prove(mut cmds, challenge, project)` | makes a proof. `Proof` or `Failed` comes in `on_news` |
| `accepted(mut cmds, key)` | your server has found the iPhone's key good. Without this every proof makes a new key |
| `forget(mut cmds)` | your server does not know the key: the next proof brings a new one |

## What your server does

1. It makes a **challenge** by chance, 16 letters or more, remembers it for some minutes, and takes it once.
2. What is signed is the SHA-256 of the challenge, below called `hash`.
3. By `kind`:

**`key`**, the first of an iPhone. `proof` is base64 of Apple's attestation (CBOR). Check as Apple says in
[Validating apps that connect to your server](https://developer.apple.com/documentation/devicecheck/validating-apps-that-connect-to-your-server): the certificates lead to
Apple's App Attest root; the number in the first certificate is SHA-256 of `authData` and `hash`; the SHA-256 of its public key is `key`; the app in it is SHA-256 of
`TEAMID.your.app.id` (yours); the counter is 0; the kind of environment is the one that you expect. Then keep the public key and the counter with `key`.

**`again`**, each later one. `proof` is base64 of an assertion (CBOR). The signature must fit the public key that you keep for `key`, over SHA-256 of `authenticatorData` and
`hash`; the app must be yours; the counter must be higher than the one you keep. Keep the new one.

**`google`**. `proof` is a token. Give it to Google (`playintegrity.googleapis.com/v1/YOUR.APP.ID:decodeIntegrityToken`, with a service account that stays on the
server). In the answer the `nonce` must be `hash` in base64 as it stands in addresses, without `=`; `requestPackageName` your app; the time a few minutes old at most;
`appRecognitionVerdict` `PLAY_RECOGNIZED`; and `deviceRecognitionVerdict` must have `MEETS_DEVICE_INTEGRITY`.

Take an existing library for it on your server, and never put the service account or any other secret into the app.

## What a phone lacks

- **iPhone:** no proof in the simulator. An app that you put onto your own iPhone while you make it may be signed for Apple's `development` environment; its keys do not count in `production`.
  A new installation has a new key.
- **Android:** a phone without Google Play has no proof. An app that did not come from Google Play is not `PLAY_RECOGNIZED`, so your own test build is not either.
- A proof says that app and phone are real. It says nothing about the person, and it does not make a bad request good: go on checking everything else.
