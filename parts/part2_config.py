#!/usr/bin/env python3
"""
Ableton Plugin Scanner - Part 2: Configuration
Regex patterns, plugin directories, known developers, and config functions.
"""

# === PART 2: CONFIG ===

UUID_RE = re.compile(
    r"[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}"
)
VERSION_RE = re.compile(r"[vV]?(\d+(?:\.\d+){1,3})")

COMMON_PLUGIN_DIRS = [
    Path("/Library/Audio/Plug-Ins/VST"),
    Path("/Library/Audio/Plug-Ins/VST3"),
    Path("/Library/Audio/Plug-Ins/Components"),
    Path.home() / "Library/Audio/Plug-Ins/VST",
    Path.home() / "Library/Audio/Plug-Ins/VST3",
    Path.home() / "Library/Audio/Plug-Ins/Components",
]

DB_HINT = os.path.expanduser(
    "~/Library/Application Support/Ableton/Live x.x.x/Preferences/"
)
CONFIG_PATH = Path.home() / ".ableton_plugin_scanner_config.json"

KNOWN_DEVELOPERS = {
    "serum": "Xfer Records",
    "cthulhu": "Xfer Records",
    "lfotool": "Xfer Records",
    "vital": "Matt Tytel",
    "vitalium": "Matt Tytel",
    "massive": "Native Instruments",
    "massive x": "Native Instruments",
    "fm8": "Native Instruments",
    "reaktor": "Native Instruments",
    "kontakt": "Native Instruments",
    "battery": "Native Instruments",
    "omnisphere": "Spectrasonics",
    "keyscape": "Spectrasonics",
    "trilian": "Spectrasonics",
    "sylenth1": "LennarDigital",
    "sylenth": "LennarDigital",
    "diva": "u-he",
    "repro": "u-he",
    "repro-1": "u-he",
    "repro-5": "u-he",
    "zebra": "u-he",
    "zebra2": "u-he",
    "hive": "u-he",
    "hive 2": "u-he",
    "ace": "u-he",
    "bazille": "u-he",
    "pigments": "Arturia",
    "analog lab": "Arturia",
    "mini v": "Arturia",
    "prophet v": "Arturia",
    "phase plant": "Kilohearts",
    "phaseplant": "Kilohearts",
    "spire": "Reveal Sound",
    "avenger": "Vengeance Sound",
    "nexus": "reFX",
    "nexus 3": "reFX",
    "nexus 4": "reFX",
    "surge": "Surge Synth Team",
    "surge xt": "Surge Synth Team",
    "pro-q": "FabFilter",
    "pro-q 2": "FabFilter",
    "pro-q 3": "FabFilter",
    "pro-c": "FabFilter",
    "pro-c 2": "FabFilter",
    "pro-l": "FabFilter",
    "pro-l 2": "FabFilter",
    "pro-r": "FabFilter",
    "pro-mb": "FabFilter",
    "saturn": "FabFilter",
    "saturn 2": "FabFilter",
    "ozone": "iZotope",
    "ozone 9": "iZotope",
    "ozone 10": "iZotope",
    "neutron": "iZotope",
    "neutron 4": "iZotope",
    "rx": "iZotope",
    "nectar": "iZotope",
    "valhalla room": "Valhalla DSP",
    "valhallaroom": "Valhalla DSP",
    "valhalla vintage verb": "Valhalla DSP",
    "valhallavintageverb": "Valhalla DSP",
    "valhalla shimmer": "Valhalla DSP",
    "valhallashimmer": "Valhalla DSP",
    "valhalla delay": "Valhalla DSP",
    "valhalladelay": "Valhalla DSP",
    "valhalla supermassive": "Valhalla DSP",
    "valhallasupermassive": "Valhalla DSP",
    "echoboy": "Soundtoys",
    "decapitator": "Soundtoys",
    "little alterboy": "Soundtoys",
    "crystallizer": "Soundtoys",
    "ssl e channel": "Waves",
    "ssl g-master": "Waves",
    "api 2500": "Waves",
    "cla-2a": "Waves",
    "cla-76": "Waves",
    "h-delay": "Waves",
    "1176": "Universal Audio",
    "la-2a": "Universal Audio",
    "neve": "Universal Audio",
    "pultec": "Universal Audio",
    "melodyne": "Celemony",
    "auto-tune": "Antares",
    "autotune": "Antares",
    "soothe": "oeksound",
    "soothe2": "oeksound",
    "gullfoss": "Soundtheory",
    "trackspacer": "Wavesfactory",
    "rc-20": "XLN Audio",
    "rc-20 retro color": "XLN Audio",
    "kickstart": "Cableguys",
    "shaperbox": "Cableguys",
    "thermal": "Output",
    "portal": "Output",
}

PLUGIN_CATEGORIES = {
    "synth": ["serum", "vital", "massive", "omnisphere", "sylenth", "diva", "pigments", "phase plant", "spire", "avenger", "nexus", "surge"],
    "eq": ["pro-q", "eq", "equalizer", "gullfoss", "soothe"],
    "compressor": ["pro-c", "compressor", "cla-2a", "cla-76", "1176", "la-2a", "ozone", "neutron"],
    "reverb": ["valhalla", "room", "verb", "reverb", "plate", "shimmer", "pro-r"],
    "delay": ["delay", "echo", "h-delay", "echoboy", "valhalladelay"],
    "distortion": ["distortion", "saturator", "decapitator", "saturn", "thermal"],
    "modulation": ["chorus", "phaser", "flanger", "tremolo", "modulation"],
    "dynamics": ["limiter", "gate", "expander", "pro-l", "pro-mb"],
    "utility": ["meter", "analyzer", "span", "levels", "loudness"],
    "pitch": ["auto-tune", "autotune", "melodyne", "pitch", "alterboy"],
    "sampler": ["kontakt", "battery", "sampler"],
    "drums": ["drums", "drummer", "ezdrummer", "superior drummer", "addictive drums"],
}

DEFAULT_CONFIG = {
    "last_folder": "",
    "db_path": "",
    "excluded_plugins": [],
    "favorites": [],
    "window_size": "1400x900",
}


def load_config():
    """Load configuration from file."""
    if CONFIG_PATH.exists():
        try:
            with open(CONFIG_PATH, "r") as f:
                config = json.load(f)
                for key, value in DEFAULT_CONFIG.items():
                    if key not in config:
                        config[key] = value
                return config
        except Exception:
            return DEFAULT_CONFIG.copy()
    return DEFAULT_CONFIG.copy()


def save_config(config):
    """Save configuration to file."""
    try:
        with open(CONFIG_PATH, "w") as f:
            json.dump(config, f, indent=2)
    except Exception as e:
        print(f"Error saving config: {e}")

# === END PART 2 ===
