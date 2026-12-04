# Social Studio Video Engine Android Companion

Genuine Android companion app for monitoring an existing Social Studio Video Engine server.

## What works (implemented)
- Save server URL.
- Check `/api/status`.
- List videos via `/api/videos` (Drafts/Final/Failed summary).

## Explicit limitations
- Does **not** run ComfyUI, Wan models, Kokoro, ffmpeg rendering, or GPU generation on Android.
- Requires existing Social Studio server running on a computer/network.
- No publishing/upload automation.

## Build
```bash
cd android
gradle assembleDebug
```
Requires JDK 17 + Android SDK. CI workflow provided.

## Compatibility
- Android 7.0+ (minSdk 24), targetSdk 34, phones/tablets.
