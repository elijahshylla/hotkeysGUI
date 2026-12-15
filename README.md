# Hotkey Panel

A Windows desktop application for launching applications and opening folders with customizable global keyboard shortcuts. It also includes aliases, a system-tray interface, and a sticky-notes overlay.

## Features

- Assign global hotkeys of up to four keys to applications and folders.
- Read Windows `.lnk` shortcut targets, arguments, and working directories.
- Launch applications using their configured working directory.
- Open folders in Windows File Explorer.
- Give shortcuts custom aliases.
- Display shortcut names in a sticky-notes overlay.
- Minimize the main panel to the system tray.
- Save hotkeys and aliases locally between runs.

## Requirements

- Windows 10 or Windows 11
- Python 3.9 or newer
- Packages listed in `requirements.txt`

Tkinter is part of the standard Windows Python installation. Make sure Tcl/Tk is selected when installing Python.

## Project structure

Keep these files together:

```text
Hotkey-Panel/
├── autokey.pyw
├── sticky_note.py
├── README.md
├── requirements.txt
└── .gitignore
```

The application creates or updates these local configuration files:

- `hotkeys.json` — hotkey mappings and launch information.
- `aliases.txt` — shortcut aliases.
- `stickykeys.txt` — data used by the sticky-notes overlay.

These files are ignored by Git because they may contain personal paths and machine-specific settings.

## Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
   cd YOUR-REPOSITORY
   ```

2. (Recommended) Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .venv\Scripts\activate
   ```

3. Install the dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

4. Ensure `autokey.pyw` and `sticky_note.py` are in the same folder.

## Running

Run from PowerShell or Command Prompt:

```powershell
python autokey.pyw
```

You can also double-click `autokey.pyw` if `.pyw` files are associated with Python on your system.

The application starts in the system tray. Use the tray icon's **Show** option to open the Hotkey Panel.

## Using the application

1. Click **+** to add a shortcut.
2. Press the desired key combination (up to four keys).
3. Select the target file or Windows shortcut.
4. Use **Edit** to change an existing shortcut or **Delete** to remove one.
5. Enter an alias and click **Set Alias** to save it.
6. Click **Sticky** to open the sticky-notes overlay.

For `.lnk` shortcuts, the application reads the target, arguments, and working directory. This is useful for applications that need to start from a particular directory.

## Configuration and privacy

`hotkeys.json`, `aliases.txt`, and `stickykeys.txt` are local application data and are excluded from version control by `.gitignore`. Create your shortcuts on each computer where you use the application.

## Dependencies

See `requirements.txt` for third-party packages. The project also uses Python standard-library modules such as `tkinter`, `json`, `os`, `subprocess`, `threading`, `ctypes`, and `pathlib`.

## Platform compatibility

This project is designed for Windows. It uses Windows-specific shortcut parsing and launching functionality and is not intended to run unchanged on macOS or Linux.

## License

No license has been specified. Add a `LICENSE` file if you want to define how others may use, modify, and distribute this project.
