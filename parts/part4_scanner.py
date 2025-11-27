#!/usr/bin/env python3
"""
Ableton Plugin Scanner - Part 4: Scanner Functions
Core scanning logic for plugins and Ableton projects.
"""

# === PART 4: SCANNER ===


def scan_installed_plugins():
    """Scan system for installed plugins."""
    installed = {}
    for plugin_dir in COMMON_PLUGIN_DIRS:
        if not plugin_dir.exists():
            continue
        for ext in ["*.vst", "*.vst3", "*.component"]:
            for plugin_path in plugin_dir.glob(ext):
                name = plugin_path.stem
                plugin_type = plugin_path.suffix.replace(".", "").upper()
                if plugin_type == "COMPONENT":
                    plugin_type = "AU"
                version = None
                try:
                    plist_path = plugin_path / "Contents" / "Info.plist"
                    if plist_path.exists():
                        with open(plist_path, "rb") as f:
                            plist = plistlib.load(f)
                            version = plist.get("CFBundleShortVersionString") or plist.get("CFBundleVersion")
                except Exception:
                    pass
                key = normalize_name(name)
                if key not in installed:
                    installed[key] = {
                        "name": name,
                        "path": str(plugin_path),
                        "type": plugin_type,
                        "version": version,
                    }
    return installed


def load_ableton_db(db_path):
    """Load Ableton database for UUID mapping."""
    uuid_map = {}
    if not db_path or not Path(db_path).exists():
        return uuid_map
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = [row[0] for row in cursor.fetchall()]
        for table in tables:
            try:
                cursor.execute(f"SELECT * FROM {table} LIMIT 100")
                rows = cursor.fetchall()
                columns = [desc[0] for desc in cursor.description]
                for row in rows:
                    row_dict = dict(zip(columns, row))
                    for col, val in row_dict.items():
                        if isinstance(val, str) and UUID_RE.match(val):
                            name_col = None
                            for nc in ["Name", "name", "PluginName", "DeviceName"]:
                                if nc in row_dict:
                                    name_col = row_dict[nc]
                                    break
                            if name_col:
                                uuid_map[val] = name_col
            except Exception:
                continue
        conn.close()
    except Exception as e:
        print(f"Error loading Ableton DB: {e}")
    return uuid_map


def build_fallback_map():
    """Build fallback plugin map from common names."""
    return {
        "Serum": "Serum (Xfer Records)",
        "Vital": "Vital (Matt Tytel)",
        "Massive X": "Massive X (Native Instruments)",
        "Omnisphere": "Omnisphere (Spectrasonics)",
        "Pro-Q 3": "Pro-Q 3 (FabFilter)",
        "Pro-C 2": "Pro-C 2 (FabFilter)",
        "Pro-L 2": "Pro-L 2 (FabFilter)",
        "Ozone 10": "Ozone 10 (iZotope)",
        "Valhalla Room": "Valhalla Room (Valhalla DSP)",
    }


def extract_plugins(als_path, uuid_map=None):
    """Extract plugins from single ALS file."""
    plugins = []
    uuid_map = uuid_map or {}
    try:
        with gzip.open(als_path, "rt", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        root = ET.fromstring(content)
        
        # Look for plugin devices
        plugin_tags = ["PluginDevice", "AuPluginDevice", "Vst3PluginDevice", "VstPluginDevice"]
        
        for elem in root.iter():
            tag = strip_ns(elem.tag)
            if tag in plugin_tags:
                plugin_name = None
                plugin_type = None
                
                if tag == "AuPluginDevice":
                    plugin_type = "AU"
                elif tag == "Vst3PluginDevice":
                    plugin_type = "VST3"
                elif tag == "VstPluginDevice":
                    plugin_type = "VST"
                else:
                    plugin_type = "Plugin"
                
                # Try to find plugin name from PluginDesc
                for desc in elem.iter():
                    desc_tag = strip_ns(desc.tag)
                    if desc_tag == "PluginDesc":
                        # Look for VstPluginInfo or AuPluginInfo
                        for info in desc:
                            info_tag = strip_ns(info.tag)
                            if info_tag in ["VstPluginInfo", "Vst3PluginInfo", "AuPluginInfo"]:
                                # Get plugin name from nested elements
                                for name_elem in info:
                                    name_tag = strip_ns(name_elem.tag)
                                    if name_tag in ["PlugName", "Name"]:
                                        val = name_elem.get("Value", "")
                                        if val:
                                            plugin_name = val
                                            break
                                if plugin_name:
                                    break
                        if plugin_name:
                            break
                
                # Fallback: try direct child elements
                if not plugin_name:
                    for child in elem:
                        child_tag = strip_ns(child.tag)
                        if child_tag in ["PluginName", "Name"]:
                            val = child.get("Value", "")
                            if val:
                                plugin_name = val
                                break
                
                # Fallback: try element attributes
                if not plugin_name:
                    for attr in ["Name", "Value"]:
                        if elem.get(attr):
                            plugin_name = elem.get(attr)
                            break
                
                if plugin_name:
                    # Check if name is a UUID and try to resolve it
                    match = UUID_RE.search(plugin_name)
                    if match:
                        uuid = match.group(0)
                        if uuid in uuid_map:
                            plugin_name = uuid_map[uuid]
                    
                    plugins.append({
                        "name": plugin_name,
                        "type": plugin_type,
                        "normalized": normalize_name(plugin_name),
                        "developer": get_developer(plugin_name),
                        "category": get_category(plugin_name),
                    })
    except Exception as e:
        print(f"Error extracting plugins from {als_path}: {e}")
    return plugins


def scan_folder(folder_path, uuid_map=None, main_only=False, progress_callback=None):
    """Scan folder for all ALS files with threading."""
    results = {}
    folder = Path(folder_path)
    if not folder.exists():
        return results
    als_files = []
    if main_only:
        for project_dir in folder.iterdir():
            if project_dir.is_dir():
                for als_file in project_dir.glob("*.als"):
                    if not als_file.name.startswith("."):
                        als_files.append(als_file)
                        break
    else:
        als_files = [f for f in folder.rglob("*.als") if not f.name.startswith(".")]
    total = len(als_files)
    completed = 0
    lock = threading.Lock()

    def process_file(als_file):
        nonlocal completed
        plugins = extract_plugins(als_file, uuid_map)
        with lock:
            completed += 1
            if progress_callback:
                progress_callback(completed, total)
        return als_file, plugins

    with ThreadPoolExecutor(max_workers=4) as executor:
        futures = {executor.submit(process_file, f): f for f in als_files}
        for future in as_completed(futures):
            try:
                als_file, plugins = future.result()
                results[str(als_file)] = {
                    "path": str(als_file),
                    "name": als_file.stem,
                    "modified": get_file_modified_date(als_file),
                    "plugins": plugins,
                }
            except Exception as e:
                print(f"Error processing file: {e}")
    return results

# === END PART 4 ===
