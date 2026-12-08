 `buildozer.spec` (Android APK Build Config)
```ini
[app]
title = Smart Canteen 360
package.name = smartcanteen360
package.domain = org.nutancollege
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 1.0
requirements = python3,kivy==2.3.0,urllib3,certifi,charset-normalizer,idna
orientation = portrait
fullscreen = 0

android.permissions = INTERNET
android.accept_sdk_license = True
android.archs = arm64-v8a

[buildozer]
log_level = 2
warn_on_root = 1

4
