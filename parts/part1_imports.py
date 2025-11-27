#!/usr/bin/env python3
"""
Ableton Plugin Scanner - Part 1: Imports
All Python imports needed for the application.
"""

# === PART 1: IMPORTS ===

import gzip
import json
import sqlite3
import re
import threading
import os
import subprocess
import plistlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from collections import Counter, defaultdict
from urllib.parse import unquote
from datetime import datetime
import xml.etree.ElementTree as ET
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext, simpledialog
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Optional: watchdog for folder monitoring
try:
    from watchdog.observers import Observer
    from watchdog.events import FileSystemEventHandler
    WATCHDOG_AVAILABLE = True
except ImportError:
    WATCHDOG_AVAILABLE = False

# === END PART 1 ===
