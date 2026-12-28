# Voice mode in a desktop window

The window's page is served by the shell, so the voice server is another origin.

## Both shells

- Give `createVoiceRoutes` the page's origin: `origins: ['tauri://localhost']` (Tauri on macOS), `['app://-']` or whatever scheme the
  Electron app registers, and the dev server's `http://localhost:<port>` in development only. A page from `file://` sends the origin
  `null`: never allow that, serve the page from the local server instead.
- Give the page the address: `mountVoice({ client: createVoiceClient({ base: 'http://127.0.0.1:<port>/voice' }) })`.
- Content Security Policy: `connect-src` needs that address; `script-src 'self'` covers the microphone's worklet when it is a file of the app.
- `Info.plist` needs `NSMicrophoneUsageDescription` with a true sentence, such as "Voice mode listens while it is on. The sound stays on
  this Mac." Without it macOS ends the app, or refuses without asking.
- A signed build with the hardened runtime needs the entitlement `com.apple.security.device.audio-input`. A development build works without
  it, so **check the signed app**.
- In development the permission belongs to the program that started the app (the terminal or the editor): macOS asks for that one.
- After a refusal macOS does not ask again: System Settings, Privacy & Security, Microphone.

## Tauri 2

- `src-tauri/Info.plist` beside `tauri.conf.json` is merged into the app; the entitlements file is named in
  `bundle.macOS.entitlements`.
- The page needs a secure context for `navigator.mediaDevices`: `tauri://localhost` is one.

## Electron

- `session.setPermissionRequestHandler`: allow `media` for the app's own page only, and refuse the rest.
- `systemPreferences.askForMediaAccess('microphone')` in the main process before the first use.

Only the LLM-IDE part (Tauri) has been in use. Check the Electron part against its current documentation before you rely on it.
