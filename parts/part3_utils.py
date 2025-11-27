#!/usr/bin/env python3
"""
Ableton Plugin Scanner - Part 3: Utility Functions
Helper functions for plugin name normalization, developer lookup, etc.
"""

# === PART 3: UTILS ===


def strip_ns(tag):
    """Strip XML namespace from tag."""
    if "}" in tag:
        return tag.split("}", 1)[1]
    return tag


def normalize_name(name):
    """Normalize plugin name for comparison."""
    if not name:
        return ""
    name = unquote(name)
    name = re.sub(r"\s*\(.*?\)\s*", " ", name)
    name = re.sub(r"\s*(VST|VST3|AU|x64|x86|Stereo|Mono)\s*", " ", name, flags=re.IGNORECASE)
    name = re.sub(r"\s+", " ", name).strip()
    return name


def is_native(device_name):
    """Check if device is native Ableton device."""
    native_prefixes = [
        "Ableton", "Audio Effect", "MIDI Effect", "Instrument",
        "Operator", "Sampler", "Simpler", "Wavetable", "Drift",
        "Analog", "Collision", "Electric", "Tension",
        "Compressor", "Glue Compressor", "Multiband Dynamics",
        "EQ Eight", "EQ Three", "Channel EQ", "Auto Filter",
        "Reverb", "Delay", "Echo", "Chorus", "Phaser", "Flanger",
        "Saturator", "Overdrive", "Amp", "Cabinet", "Pedal",
        "Utility", "Limiter", "Gate", "Corpus", "Resonators",
        "Vocoder", "Frequency Shifter", "Ring Mod", "Erosion",
        "Redux", "Vinyl Distortion", "Beat Repeat", "Looper",
        "Drum Rack", "Instrument Rack", "Audio Effect Rack",
        "MIDI Effect Rack", "Arpeggiator", "Chord", "Note Length",
        "Pitch", "Random", "Scale", "Velocity"
    ]
    if not device_name:
        return False
    for prefix in native_prefixes:
        if device_name.lower().startswith(prefix.lower()):
            return True
    return False


def get_developer(plugin_name):
    """Get developer name for plugin."""
    if not plugin_name:
        return "Unknown"
    name_lower = plugin_name.lower()
    for key, developer in KNOWN_DEVELOPERS.items():
        if key in name_lower:
            return developer
    return "Unknown"


def get_category(plugin_name):
    """Get category for plugin."""
    if not plugin_name:
        return "Other"
    name_lower = plugin_name.lower()
    for category, keywords in PLUGIN_CATEGORIES.items():
        for keyword in keywords:
            if keyword in name_lower:
                return category.title()
    return "Other"


def get_file_modified_date(file_path):
    """Get file modification date."""
    try:
        mtime = os.path.getmtime(file_path)
        return datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M")
    except Exception:
        return "Unknown"


def open_in_finder(file_path):
    """Open file location in Finder (macOS)."""
    try:
        subprocess.run(["open", "-R", str(file_path)], check=True)
    except Exception as e:
        print(f"Error opening in Finder: {e}")

# === END PART 3 ===
