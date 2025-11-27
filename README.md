# Ableton Plugin Scanner — Enhanced Edition

A powerful Python tool to scan your Ableton Live projects and analyze plugin usage.

## Features

### 🔍 Analysis
- **Missing Plugin Detection** - Find plugins used in projects but not installed
- **Plugin Version Tracking** - Extract versions from installed plugins
- **Duplicate Detection** - Find plugins used in multiple formats (VST2/VST3/AU)
- **Project Compatibility Check** - Check if projects work on other systems
- **Developer Info** - Shows plugin manufacturer (100+ plugins mapped)

### 🗂️ Organization
- **Plugin Categories** - Group by type (Synth, EQ, Compressor, Reverb, etc.)
- **Favorites System** - Mark plugins with ⭐
- **Search/Filter** - Filter all tabs by name, developer, or category

### 📁 Project Management
- **Open in Finder** - Right-click to reveal .als file location
- **Project Date Info** - See when projects were last modified
- **Batch Operations** - Analyze multiple projects together

### 🔧 Technical
- **Watch Folder** - Auto-rescan when new projects are added
- **7 Tabs** - Combined, By Format, Third-Party, Native, By Category, By Developer, Excluded
- **CSV Export** - Export scan results and missing plugins

## Installation

```bash
pip install matplotlib
pip install watchdog  # Optional, for folder watching
```

## Usage

```bash
python ableton_scanner_enhanced.py
```

## Requirements
- Python 3.8+
- macOS (uses macOS plugin paths and Finder integration)
- matplotlib
- watchdog (optional)

## License
MIT