#!/usr/bin/env python3
"""
Combine Parts Script for Ableton Plugin Scanner.
Combines all part files into a single executable script.
"""

import os
from pathlib import Path


def combine_parts():
    """Combine all part files into ableton_scanner_enhanced.py."""
    script_dir = Path(__file__).parent
    parts_dir = script_dir / "parts"
    output_file = script_dir / "ableton_scanner_enhanced.py"
    
    # Find all part files and sort by part number
    part_files = sorted(parts_dir.glob("part*.py"), key=lambda x: int(x.stem.replace("part", "").split("_")[0]))
    
    if not part_files:
        print("Error: No part files found in parts/ folder.")
        return False
    
    print(f"Found {len(part_files)} part files:")
    for pf in part_files:
        print(f"  - {pf.name}")
    
    combined_lines = [
        '#!/usr/bin/env python3',
        '"""',
        'Ableton Plugin Scanner - Enhanced Edition',
        'Auto-generated from part files. Do not edit directly.',
        '"""',
        '',
    ]
    
    for part_file in part_files:
        print(f"Processing: {part_file.name}")
        with open(part_file, "r") as f:
            lines = f.readlines()
        
        # Track state
        skip_header = True
        in_docstring = False
        
        for line in lines:
            stripped = line.strip()
            
            if skip_header:
                # Skip shebang
                if stripped.startswith("#!"):
                    continue
                
                # Handle multi-line docstrings
                if in_docstring:
                    # Check for end of docstring
                    if '"""' in stripped or "'''" in stripped:
                        in_docstring = False
                    continue
                
                # Start of docstring
                if stripped.startswith('"""') or stripped.startswith("'''"):
                    quote = stripped[:3]
                    # Check if it's a single-line docstring (has both opening and closing)
                    if stripped.count(quote) >= 2:
                        continue
                    # Start of multi-line docstring
                    in_docstring = True
                    continue
                
                # Skip empty lines and comments at the start
                if stripped == "" or stripped.startswith("#"):
                    continue
                
                # Found actual code, stop skipping
                skip_header = False
            
            # Skip marker lines
            if stripped.startswith("# === PART") or stripped.startswith("# === END PART"):
                continue
            
            combined_lines.append(line.rstrip())
    
    # Write combined file
    with open(output_file, "w") as f:
        f.write("\n".join(combined_lines))
        f.write("\n")
    
    print(f"\nSuccess! Combined script created: {output_file}")
    print("\nTo run the application:")
    print("  python ableton_scanner_enhanced.py")
    
    return True


if __name__ == "__main__":
    combine_parts()
