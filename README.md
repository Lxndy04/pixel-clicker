A Python/Tkinter program that monitors a screen pixel and clicks automatically when a target color appears.

## Features
- User-defined RGB values
- Optional pixel offset from center
- Start/Stop monitoring via GUI

## Build
Use PyInstaller to create a Windows executable:

```bash
pyinstaller --onefile --noconsole trigger.py --distpath . --workpath build --specpath .