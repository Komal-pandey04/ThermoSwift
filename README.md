# 🌡 ThermoSwift Pro

A premium, App Store–quality temperature converter desktop application built
entirely with **Python** and **CustomTkinter** — no HTML, CSS, JavaScript,
React, or web frameworks involved.

![Theme](https://img.shields.io/badge/UI-CustomTkinter-FF7A00) ![Python](https://img.shields.io/badge/Python-3.9+-2979FF)

## ✨ Features

- Modern dark UI with glassmorphism-style rounded cards
- Convert between **Celsius**, **Fahrenheit**, and **Kelvin**
- Animated convert button, fading result display, spinning swap icon
- Temperature status badges: ❄ Cold · 😊 Normal · 🔥 Warm · ☀ Hot
- One-tap presets: Freezing, Room Temp, Body Temp, Boiling
- Persistent conversion history (`history.json`) with clear / export-to-CSV
- Copy result to clipboard
- Live statistics panel (total conversions, most-used scale, last used)
- Rotating "Did You Know?" temperature facts
- Full settings panel: dark/light mode, font size, decimal precision, reset app
- Keyboard shortcuts and responsive window resizing

## 📁 Project Structure

```
thermoswift_pro/
│
├── main.py            # Application entry point & all UI construction
├── converter.py        # Temperature conversion formulas & status logic
├── utils.py            # History, statistics, facts, settings, CSV export
├── history.json         # Persisted conversion history (auto-created/updated)
├── settings.json         # Persisted user preferences (auto-created)
├── requirements.txt
├── assets/
│   ├── icons/
│   └── images/
└── README.md
```

## 🚀 Getting Started

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the app

```bash
python main.py
```

## ⌨️ Keyboard Shortcuts

| Shortcut          | Action                     |
|--------------------|-----------------------------|
| `Enter`            | Convert                     |
| `Ctrl + S`         | Swap units                  |
| `Ctrl + R`         | Show a new random fact      |
| `Ctrl + Shift + C` | Copy result to clipboard    |
| `Esc`              | Focus the input field       |

## 🎨 Color Palette

| Role        | Hex        |
|-------------|------------|
| Background  | `#0A0A0A`  |
| Card        | `#161616`  |
| Primary     | `#FF7A00`  |
| Secondary   | `#2979FF`  |
| Text        | `#FFFFFF`  |
| Subtext     | `#A0A0A0`  |
| Success     | `#00C853`  |

## 🧮 Conversion Formulas

**From Celsius:**  `F = (C × 9/5) + 32`  ·  `K = C + 273.15`
**From Fahrenheit:** `C = (F − 32) × 5/9`  ·  `K = C + 273.15`
**From Kelvin:**   `C = K − 273.15`  ·  `F = (C × 9/5) + 32`

## 📦 Packaging into a Standalone Executable

ThermoSwift Pro is fully compatible with [PyInstaller](https://pyinstaller.org/).

1. Install PyInstaller (already included in `requirements.txt`):

   ```bash
   pip install pyinstaller
   ```

2. Build a single-file, windowed executable:

   ```bash
   pyinstaller --onefile --windowed main.py
   ```

3. Find your executable inside the generated `dist/` folder.

> **Tip:** If your bundled app can't find `customtkinter`'s theme assets, add
> `--collect-all customtkinter` to the PyInstaller command:
> ```bash
> pyinstaller --onefile --windowed --collect-all customtkinter main.py
> ```

## 🛠 Tech Stack

- Python 3.x
- CustomTkinter
- tkinter (file dialogs)
- `datetime` (timestamps)
- `json` (history & settings persistence)
- `csv` (history export)

## 📄 License

Free to use, modify, and distribute for personal or educational projects.
