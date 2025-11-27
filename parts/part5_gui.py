#!/usr/bin/env python3
"""
Ableton Plugin Scanner - Part 5: GUI
Main application window with dark theme.
"""

# === PART 5: GUI ===


class ScannerApp:
    """Main application class for Ableton Plugin Scanner."""

    def __init__(self, root):
        self.root = root
        self.root.title("Ableton Plugin Scanner")
        self.root.geometry("1400x900")
        self.config = load_config()
        self.uuid_map = {}
        self.scan_results = {}
        self.installed_plugins = {}
        self.all_plugins = []
        self.setup_styles()
        self.create_widgets()
        self.log("Ableton Plugin Scanner initialized.")

    def setup_styles(self):
        """Configure dark theme styles."""
        self.bg_color = "#111214"
        self.fg_color = "#ffffff"
        self.accent_color = "#0a84ff"
        self.root.configure(bg=self.bg_color)
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(".", background=self.bg_color, foreground=self.fg_color)
        style.configure("TFrame", background=self.bg_color)
        style.configure("TLabel", background=self.bg_color, foreground=self.fg_color)
        style.configure("TButton", background="#2a2a2a", foreground=self.fg_color)
        style.configure("TEntry", fieldbackground="#2a2a2a", foreground=self.fg_color)
        style.configure("TNotebook", background=self.bg_color)
        style.configure("TNotebook.Tab", background="#2a2a2a", foreground=self.fg_color, padding=[10, 5])
        style.map("TNotebook.Tab", background=[("selected", self.accent_color)])
        style.configure("Treeview", background="#1a1a1a", foreground=self.fg_color, fieldbackground="#1a1a1a")
        style.configure("Treeview.Heading", background="#2a2a2a", foreground=self.fg_color)
        style.map("Treeview", background=[("selected", self.accent_color)])
        style.configure("Horizontal.TProgressbar", background=self.accent_color, troughcolor="#2a2a2a")

    def create_widgets(self):
        """Create main application widgets."""
        top_frame = ttk.Frame(self.root)
        top_frame.pack(fill=tk.X, padx=10, pady=5)
        ttk.Button(top_frame, text="Select Folder", command=self.select_folder).pack(side=tk.LEFT, padx=5)
        ttk.Button(top_frame, text="Scan", command=self.scan).pack(side=tk.LEFT, padx=5)
        ttk.Button(top_frame, text="Scan Main Only", command=self.scan_main_only).pack(side=tk.LEFT, padx=5)
        ttk.Button(top_frame, text="Load DB", command=self.load_db).pack(side=tk.LEFT, padx=5)
        ttk.Button(top_frame, text="Clear", command=self.clear_results).pack(side=tk.LEFT, padx=5)
        ttk.Button(top_frame, text="Export CSV", command=self.export_csv).pack(side=tk.LEFT, padx=5)
        ttk.Label(top_frame, text="Search:").pack(side=tk.LEFT, padx=(20, 5))
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", self.on_search)
        search_entry = ttk.Entry(top_frame, textvariable=self.search_var, width=30)
        search_entry.pack(side=tk.LEFT, padx=5)
        self.folder_label = ttk.Label(top_frame, text="No folder selected")
        self.folder_label.pack(side=tk.RIGHT, padx=10)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        self.tabs = {}
        tab_names = ["All Plugins", "Third-Party", "Native", "By Developer"]
        for tab_name in tab_names:
            frame = ttk.Frame(self.notebook)
            self.notebook.add(frame, text=tab_name)
            tree = ttk.Treeview(frame, columns=("Plugin", "Developer", "Category", "Count"), show="headings")
            tree.heading("Plugin", text="Plugin Name")
            tree.heading("Developer", text="Developer")
            tree.heading("Category", text="Category")
            tree.heading("Count", text="Count")
            tree.column("Plugin", width=300)
            tree.column("Developer", width=200)
            tree.column("Category", width=150)
            tree.column("Count", width=80)
            scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=tree.yview)
            tree.configure(yscrollcommand=scrollbar.set)
            tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            tree.bind("<Double-1>", self.on_double_click)
            self.tabs[tab_name] = tree
        bottom_frame = ttk.Frame(self.root)
        bottom_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        left_bottom = ttk.Frame(bottom_frame)
        left_bottom.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.progress = ttk.Progressbar(left_bottom, mode="determinate")
        self.progress.pack(fill=tk.X, pady=5)
        self.output = scrolledtext.ScrolledText(left_bottom, height=10, bg="#1a1a1a", fg=self.fg_color, insertbackground=self.fg_color)
        self.output.pack(fill=tk.BOTH, expand=True)
        right_bottom = ttk.Frame(bottom_frame)
        right_bottom.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))
        self.fig = Figure(figsize=(5, 3), facecolor=self.bg_color)
        self.ax = self.fig.add_subplot(111)
        self.ax.set_facecolor(self.bg_color)
        self.ax.tick_params(colors=self.fg_color)
        self.ax.spines["bottom"].set_color(self.fg_color)
        self.ax.spines["top"].set_color(self.bg_color)
        self.ax.spines["left"].set_color(self.fg_color)
        self.ax.spines["right"].set_color(self.bg_color)
        self.canvas = FigureCanvasTkAgg(self.fig, master=right_bottom)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def log(self, message):
        """Add message to output log."""
        self.output.insert(tk.END, f"{message}\n")
        self.output.see(tk.END)

    def select_folder(self):
        """Open folder selection dialog."""
        folder = filedialog.askdirectory(initialdir=self.config.get("last_folder", ""))
        if folder:
            self.config["last_folder"] = folder
            save_config(self.config)
            self.folder_label.config(text=folder)
            self.log(f"Selected folder: {folder}")

    def scan(self):
        """Scan selected folder for plugins."""
        folder = self.config.get("last_folder", "")
        if not folder:
            messagebox.showwarning("No Folder", "Please select a folder first.")
            return
        self.log(f"Scanning folder: {folder}")
        self.progress["value"] = 0

        def progress_callback(completed, total):
            self.progress["value"] = (completed / total) * 100 if total > 0 else 0
            self.root.update_idletasks()

        def run_scan():
            self.scan_results = scan_folder(folder, self.uuid_map, main_only=False, progress_callback=progress_callback)
            self.root.after(0, self.process_results)

        threading.Thread(target=run_scan, daemon=True).start()

    def scan_main_only(self):
        """Scan only main project files."""
        folder = self.config.get("last_folder", "")
        if not folder:
            messagebox.showwarning("No Folder", "Please select a folder first.")
            return
        self.log(f"Scanning main files only in: {folder}")
        self.progress["value"] = 0

        def progress_callback(completed, total):
            self.progress["value"] = (completed / total) * 100 if total > 0 else 0
            self.root.update_idletasks()

        def run_scan():
            self.scan_results = scan_folder(folder, self.uuid_map, main_only=True, progress_callback=progress_callback)
            self.root.after(0, self.process_results)

        threading.Thread(target=run_scan, daemon=True).start()

    def load_db(self):
        """Load Ableton database file."""
        db_file = filedialog.askopenfilename(
            title="Select Ableton Database",
            filetypes=[("SQLite Database", "*.db"), ("All Files", "*.*")],
            initialdir=os.path.expanduser("~/Library/Application Support/Ableton/")
        )
        if db_file:
            self.uuid_map = load_ableton_db(db_file)
            self.config["db_path"] = db_file
            save_config(self.config)
            self.log(f"Loaded database: {db_file}")
            self.log(f"Found {len(self.uuid_map)} UUID mappings.")

    def clear_results(self):
        """Clear all results."""
        self.scan_results = {}
        self.all_plugins = []
        for tree in self.tabs.values():
            for item in tree.get_children():
                tree.delete(item)
        self.ax.clear()
        self.canvas.draw()
        self.log("Results cleared.")

    def process_results(self):
        """Process scan results and update UI."""
        self.all_plugins = []
        plugin_counts = Counter()
        for project_data in self.scan_results.values():
            for plugin in project_data["plugins"]:
                self.all_plugins.append(plugin)
                plugin_counts[plugin["name"]] += 1
        self.log(f"Found {len(self.all_plugins)} plugin usages in {len(self.scan_results)} projects.")
        self.update_tabs()
        self.update_chart(plugin_counts)

    def update_tabs(self):
        """Update all tab views with plugin data."""
        for tree in self.tabs.values():
            for item in tree.get_children():
                tree.delete(item)
        plugin_data = {}
        for plugin in self.all_plugins:
            name = plugin["name"]
            if name not in plugin_data:
                plugin_data[name] = {
                    "name": name,
                    "developer": plugin["developer"],
                    "category": plugin["category"],
                    "count": 0,
                    "native": is_native(name),
                }
            plugin_data[name]["count"] += 1
        search_term = self.search_var.get().lower()
        for name, data in sorted(plugin_data.items(), key=lambda x: x[1]["count"], reverse=True):
            if search_term and search_term not in name.lower() and search_term not in data["developer"].lower():
                continue
            values = (data["name"], data["developer"], data["category"], data["count"])
            self.tabs["All Plugins"].insert("", tk.END, values=values)
            if not data["native"]:
                self.tabs["Third-Party"].insert("", tk.END, values=values)
            else:
                self.tabs["Native"].insert("", tk.END, values=values)
        developer_counts = Counter()
        for plugin in self.all_plugins:
            developer_counts[plugin["developer"]] += 1
        for developer, count in sorted(developer_counts.items(), key=lambda x: x[1], reverse=True):
            if search_term and search_term not in developer.lower():
                continue
            self.tabs["By Developer"].insert("", tk.END, values=(developer, "", "", count))

    def update_chart(self, plugin_counts):
        """Update chart with top 10 plugins."""
        self.ax.clear()
        top_10 = plugin_counts.most_common(10)
        if top_10:
            names = [item[0][:20] for item in top_10]
            counts = [item[1] for item in top_10]
            bars = self.ax.barh(names[::-1], counts[::-1], color=self.accent_color)
            self.ax.set_xlabel("Usage Count", color=self.fg_color)
            self.ax.set_title("Top 10 Plugins", color=self.fg_color)
            self.ax.tick_params(colors=self.fg_color)
        self.canvas.draw()

    def on_search(self, *args):
        """Handle search input change."""
        self.update_tabs()

    def on_double_click(self, event):
        """Handle double-click on plugin row."""
        tree = event.widget
        selection = tree.selection()
        if not selection:
            return
        item = tree.item(selection[0])
        plugin_name = item["values"][0]
        projects = []
        for path, data in self.scan_results.items():
            for plugin in data["plugins"]:
                if plugin["name"] == plugin_name:
                    projects.append(f"{data['name']} ({data['modified']})")
                    break
        if projects:
            message = f"Projects using {plugin_name}:\n\n" + "\n".join(projects[:20])
            if len(projects) > 20:
                message += f"\n\n... and {len(projects) - 20} more"
            messagebox.showinfo("Plugin Usage", message)

    def export_csv(self):
        """Export results to CSV file."""
        if not self.all_plugins:
            messagebox.showwarning("No Data", "No data to export. Please scan first.")
            return
        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")],
            initialfile="plugin_report.csv"
        )
        if file_path:
            try:
                with open(file_path, "w") as f:
                    f.write("Plugin,Developer,Category,Count\n")
                    plugin_counts = Counter()
                    for plugin in self.all_plugins:
                        plugin_counts[(plugin["name"], plugin["developer"], plugin["category"])] += 1
                    for (name, developer, category), count in sorted(plugin_counts.items()):
                        f.write(f'"{name}","{developer}","{category}",{count}\n')
                self.log(f"Exported to: {file_path}")
                messagebox.showinfo("Export Complete", f"Data exported to {file_path}")
            except Exception as e:
                messagebox.showerror("Export Error", f"Error exporting: {e}")


def main():
    """Main entry point."""
    root = tk.Tk()
    app = ScannerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

# === END PART 5 ===
