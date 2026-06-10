# Mobile Debug Metro Startup

Date: 2026-06-10

Symptom: Android debug app shows "Unable to load script" on launch.

Root cause: The debug APK does not include `assets/index.android.bundle`. React Native debug builds expect Metro on port 8081. The release APK includes `assets/index.android.bundle`.

Evidence:
- `tar -tf mobile/builds/citas-debug-universal.apk` found no `assets/index.android.bundle`.
- `tar -tf mobile/builds/citas-release-universal.apk` found `assets/index.android.bundle`.
- No process was listening on port 8081 before starting Metro.

Fix:
- Started Expo/Metro on port 8081.
- Documented the required debug startup flow in `README.md`.
- Ignored temporary Metro logs in `.gitignore`.

Status: DONE_WITH_CONCERNS

Concern: No Android device or emulator was connected during verification, so device-side reload was not verified. If using a physical device, run `adb reverse tcp:8081 tcp:8081` after connecting it.
