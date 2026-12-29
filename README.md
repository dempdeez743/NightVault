NightVault — Password Manager

An offline, dark-themed password manager for Windows. Uses AES-256-GCM encryption, with a key derived from a master password via PBKDF2 (600,000 iterations). No cloud connectivity or network requests.



!\[Python](https://img.shields.io/badge/python-3.10%2B-blue) !\[License](https://img.shields.io/badge/license-MIT-green) !\[Platform](https://img.shields.io/badge/platform-Windows-lightgrey)



Features

Modern dark-themed interface (built with `customtkinter`)

AES-256-GCM encryption, PBKDF2-SHA256 (600k iterations)

Local storage: `%APPDATA%\\NightVault\\nightvault.dat`

Atomic file writing (prevents data corruption in case of a crash)

Password generator with a strength indicator

Automatic clipboard clearing after 20 seconds

Russian / English language support (selectable on first launch)

Animations: status pulsing, row hover effects, and toast notifications

Compiled into a single `.exe` file using PyInstaller

Custom diamond-shaped icon in the window title bar and taskbar (no external files required)

Screenshot

![NightVault](screenshot.png)


Running from Source

Requires Python 3.10+.



py -m pip install -r requirements.txt

py password\_manager.py

Open BUILD_EXE_WINDOWS.bat, to compile the file yourself
