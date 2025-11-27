# Ableton Plugin Scanner

A Python tool to scan Ableton Live projects (.als files) and analyze plugin usage across your projects.

## Features

- **Scan Projects** - Scan folders for Ableton Live projects
- **Plugin Detection** - Extract all VST, VST3, and AU plugins used
- **Developer Info** - Automatic developer identification for 100+ plugins
- **Category Classification** - Group plugins by type (Synth, EQ, Compressor, etc.)
- **Dark Theme UI** - Modern dark interface
- **Search & Filter** - Filter plugins by name or developer
- **Tabbed Views** - All Plugins, Third-Party, Native, By Developer
- **Top 10 Chart** - Visual chart of most-used plugins
- **CSV Export** - Export results for further analysis
- **Double-click Details** - See which projects use each plugin

## Installation

1. Install Python 3.9 or later
2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Option 1: Run Combined Script

First, combine the parts:

```bash
python combine_parts.py
```

Then run the application:

```bash
python ableton_scanner_enhanced.py
```

### Option 2: Run Directly

You can also run Part 5 directly if you combine imports manually.

## File Structure

```
ableton-plugin-scanner/
├── README.md
├── requirements.txt
├── combine_parts.py
├── ableton_scanner_enhanced.py  (generated)
└── parts/
    ├── part1_imports.py
    ├── part2_config.py
    ├── part3_utils.py
    ├── part4_scanner.py
    └── part5_gui.py
```

## Requirements

- Python 3.9+
- macOS (uses macOS plugin paths and Finder integration)
- matplotlib
- watchdog (optional)

## License

MIT