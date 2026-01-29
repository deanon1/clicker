[app]

# (str) Title of your application
title = Счетчик Пропусков

# (str) Package name
package.name = skipcounterpro

# (str) Package domain (needed for android/ios packaging)
package.domain = org.skipcounterpro

# (str) Source code where the main.py live
source.dir = .

# (list) Source files to include (let empty to include all the files)
source.include_exts = py,png,jpg,kv,atlas,json

# (str) Application versioning (method 1)
version = 2.0

# (list) Application requirements
requirements = python3,kivy==2.3.0,pillow

# (str) Presplash of the application
#presplash.filename = %(source.dir)s/data/presplash.png

# (str) Icon of the application
icon.filename = %(source.dir)s/icons/icon_512.png

# (str) Adaptive icon for Android
android.adaptive_icon.foreground = %(source.dir)s/icons/icon_adaptive_foreground.png
android.adaptive_icon.background = #1E3C78

# (list) Supported orientations
orientation = portrait

# (bool) Indicate if the application should be fullscreen or not
fullscreen = 0

#
# Android specific
#

# (list) Permissions
android.permissions = WRITE_EXTERNAL_STORAGE, READ_EXTERNAL_STORAGE

# (int) Target Android API, should be as high as possible.
android.api = 31

# (int) Minimum API your APK will support.
android.minapi = 21

# (str) Android NDK version to use
android.ndk = 23b

# (bool) If True, then skip trying to update the Android sdk
android.skip_update = False

# (bool) If True, then automatically accept SDK license
android.accept_sdk_license = True

# (list) The Android arch to build for, choices: armeabi-v7a, arm64-v8a, x86, x86_64
android.archs = arm64-v8a

#
# iOS specific
#

# (str) Path to a custom kivy-ios folder
#ios.kivy_ios_dir = ../kivy-ios

# (str) Name of the certificate to use for signing the debug version
#ios.debug_certificate = /path/to/debug/certificate.pem

# (str) Name of the certificate to use for signing the release version
#ios.release_certificate = /path/to/release/certificate.pem

# (str) Path to a custom python-for-ios folder
#ios.python_for_ios_dir = ../python-for-ios

# (str) Name of the provisioning profile to use for signing the release version
#ios.provisioning_profile = /path/to/profile.mobileprovision

# (str) Name of the team to use for signing the release version
#ios.team_id = ABCDE12345

#
# Kivy specific
#

# (str) Supported orientations (valid choices are: landscape, sensorLandscape, portrait or all)
kivy.orientation = portrait

# (list) Permissions to request from the user
#kivy.permissions = camera, audio

# (int) Minimum API required
#kivy.min_api = 21

# (int) Android NDK API to use
#kivy.ndk_api = 21

# (bool) Use Kivy's experimental window provider
#kivy.window_provider = experimental
