"""
Minimum Service Centers — DP Visualization & Interactive GUI
===================================================================
Problem: Place minimum service centers on a tree so every node is covered
Root idea: Dynamic programming on tree (place / don't place recurrence)

Features:
- Tree presets (linear, balanced, skewed, full) + random tree generator
- Interactive Tk GUI with canvas visualization and colored node states
- Step-by-step DP animation with per-node processing, logging and delays
- DP recurrence shown and intermediate DP values displayed on nodes
- Manual toggling of centers, run/stop controls, and result summary
- Exportable visual snapshots via canvas (useful for reports)
"""



import tkinter as tk
from tkinter import ttk, messagebox
import time
import threading

# -------------------------------
# Tree Node & DP Calculation
# -------------------------------
class TreeNode:
    def __init__(self, val=0, left=None, right=None, name=None):
        self.val = val
        self.left = left
        self.right = right
        self.name = name  # Node label
        self.center = False  # service center
        self.covered = False  # covered by parent/child
        self.processing = False  # currently being processed
        self.dp_not_placed = 0  # DP value when not placed
        self.dp_placed = 0  # DP value when placed

def min_service_centers_dp(node, animate=None, delay=0.5, step_callback=None):
   
    if not node:
        return 0, 0

    # Mark as processing
    if animate:
        node.processing = True
        animate()
        if step_callback:
            step_callback(f"Processing node {node.name}...", "processing")
        time.sleep(delay)

    # Recursively solve for children
    left_not, left_placed = min_service_centers_dp(node.left, animate, delay, step_callback)
    right_not, right_placed = min_service_centers_dp(node.right, animate, delay, step_callback)

    # DP transitions:
    # If we place a center here: cost = 1 + min cost of left subtree + min cost of right subtree
    place_here = 1 + min(left_not, left_placed) + min(right_not, right_placed)
    
    # If we don't place here: children must have centers to cover themselves
    dont_place = left_placed + right_placed

    # Store DP values
    node.dp_not_placed = dont_place
    node.dp_placed = place_here

    if animate:
        node.processing = False
        # Decide based on DP
        if place_here <= dont_place:
            node.center = True
            node.covered = True
            if step_callback:
                step_callback(
                    f"Node {node.name}: Place center here (cost={place_here}) ≤ Don't place (cost={dont_place})",
                    "center"
                )
        else:
            node.center = False
            node.covered = True
            if step_callback:
                step_callback(
                    f"Node {node.name}: Don't place (cost={dont_place}) < Place here (cost={place_here})",
                    "covered"
                )
        animate()
        time.sleep(delay)

    return dont_place, place_here

def count_centers(node):
    """Count total centers in tree"""
    if not node:
        return 0
    count = 1 if node.center else 0
    return count + count_centers(node.left) + count_centers(node.right)

def get_tree_depth(node):
    """Get maximum depth of tree"""
    if not node:
        return 0
    return 1 + max(get_tree_depth(node.left), get_tree_depth(node.right))

def get_node_count(node):
    """Count total nodes in tree"""
    if not node:
        return 0
    return 1 + get_node_count(node.left) + get_node_count(node.right)

# -------------------------------
# GUI Class
# -------------------------------
class TreeGUI:
    def __init__(self):
        self.root_node = None
        self.node_coords = {}
        self.node_radius = 25
        self.is_running = False
        self.stop_requested = False
        
        self._setup_colors()
        self._setup_window()
        self._setup_ui()
        self._create_default_tree()
        
        self.root.mainloop()

    def _setup_colors(self):
        self.colors = {
            "bg": "#0f1419",
            "card": "#1a1f2e",
            "accent": "#61afef",
            "accent2": "#e06c75",
            "text": "#abb2bf",
            "success": "#98c379",
            "warning": "#e5c07b",
            "surface": "#282c34",
            "center": "#98c379",       # Green for service centers
            "covered": "#e5c07b",       # Yellow for covered nodes
            "uncovered": "#61afef",     # Blue for uncovered
            "processing": "#e06c75",    # Red for currently processing
            "canvas_bg": "#0d1117",
            "hover": "#3e4452",
            "border": "#424854"
        }
        self.hover_node = None

    def _setup_window(self):
        self.root = tk.Tk()
        self.root.title("🖧 Minimum Service Centers - DP Visualization")
        self.root.geometry("1400x900")
        self.root.configure(bg=self.colors["bg"])
        self.root.minsize(1000, 700)
        
        # Bind keyboard shortcuts
        self.root.bind("<space>", lambda e: self.run_animation() if not self.is_running else None)
        self.root.bind("<Escape>", lambda e: self.stop_animation() if self.is_running else None)
        self.root.bind("<r>", lambda e: self.reset_tree())
        
        # Style
        style = ttk.Style()
        style.theme_use("clam")
        
        style.configure("Run.TButton", font=("Arial", 11, "bold"),
                        foreground="white", background=self.colors["accent"], padding=8)
        style.configure("Stop.TButton", font=("Arial", 11, "bold"),
                        foreground="white", background=self.colors["accent2"], padding=8)
        style.configure("Secondary.TButton", font=("Arial", 10),
                        foreground="white", background=self.colors["surface"], padding=6)
        
        style.map("Run.TButton", background=[("active", "#7aa2f7")])
        style.map("Stop.TButton", background=[("active", "#f7768e")])

    def _setup_ui(self):
        # Main container
        main_frame = tk.Frame(self.root, bg=self.colors["bg"])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Left panel - Controls
        left_panel = tk.Frame(main_frame, bg=self.colors["card"], width=300)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 15))
        left_panel.pack_propagate(False)
        
        self._setup_controls(left_panel)
        
        # Middle panel - Tree visualization
        middle_panel = tk.Frame(main_frame, bg=self.colors["bg"])
        middle_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 15))
        
        self._setup_visualization(middle_panel)
        
        # Right panel - Algorithm steps
        right_panel = tk.Frame(main_frame, bg=self.colors["card"], width=320)
        right_panel.pack(side=tk.RIGHT, fill=tk.Y)
        right_panel.pack_propagate(False)
        
        self._setup_steps_panel(right_panel)

    def _setup_controls(self, parent):
        # Title
        tk.Label(parent, text="⚙️ Configuration", font=("Arial", 14, "bold"),
                 bg=self.colors["card"], fg=self.colors["accent"]).pack(pady=15)
        
        # Tree presets
        preset_frame = tk.Frame(parent, bg=self.colors["card"])
        preset_frame.pack(fill=tk.X, padx=15, pady=5)
        
        tk.Label(preset_frame, text="Tree Preset:", font=("Arial", 10, "bold"),
                 bg=self.colors["card"], fg=self.colors["text"]).pack(anchor="w")
        
        self.preset_var = tk.StringVar(value="Linear Chain")
        presets = ["Linear Chain", "Balanced Binary", "Left Skewed", "Full Binary", "Custom (Click)"]
        preset_menu = ttk.OptionMenu(preset_frame, self.preset_var, "Linear Chain", *presets,
                                     command=self._on_preset_change)
        preset_menu.pack(fill=tk.X, pady=5)
        
        # Animation speed
        speed_frame = tk.Frame(parent, bg=self.colors["card"])
        speed_frame.pack(fill=tk.X, padx=15, pady=10)
        
        tk.Label(speed_frame, text="Animation Speed:", font=("Arial", 10, "bold"),
                 bg=self.colors["card"], fg=self.colors["text"]).pack(anchor="w")
        
        self.speed_var = tk.DoubleVar(value=0.5)
        speed_scale = ttk.Scale(speed_frame, from_=0.1, to=2.0, variable=self.speed_var,
                                orient="horizontal")
        speed_scale.pack(fill=tk.X, pady=5)
        
        self.speed_label = tk.Label(speed_frame, text="0.5s delay", font=("Arial", 9),
                                    bg=self.colors["card"], fg=self.colors["accent"])
        self.speed_label.pack()
        self.speed_var.trace("w", self._update_speed_label)
        
        # Buttons with better layout
        btn_frame = tk.Frame(parent, bg=self.colors["card"])
        btn_frame.pack(fill=tk.X, padx=15, pady=15)
        
        self.run_btn = ttk.Button(btn_frame, text="▶ Run DP (Space)", 
                                  style="Run.TButton", command=self.run_animation)
        self.run_btn.pack(fill=tk.X, pady=3)
        
        self.stop_btn = ttk.Button(btn_frame, text="⬛ Stop (Esc)", 
                                   style="Stop.TButton", command=self.stop_animation,
                                   state="disabled")
        self.stop_btn.pack(fill=tk.X, pady=3)
        
        btn_row = tk.Frame(parent, bg=self.colors["card"])
        btn_row.pack(fill=tk.X, padx=15, pady=5)
        
        ttk.Button(btn_row, text="🔄 Reset (R)", style="Secondary.TButton",
                   command=self.reset_tree).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
        
        ttk.Button(btn_row, text="🎲 Random", style="Secondary.TButton",
                   command=self.generate_random_tree).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
        
        # Legend with improved styling
        legend_frame = tk.Frame(parent, bg=self.colors["surface"], relief="flat")
        legend_frame.pack(fill=tk.X, padx=15, pady=10)
        
        tk.Label(legend_frame, text="📋 Legend", font=("Arial", 10, "bold"),
                 bg=self.colors["surface"], fg=self.colors["warning"]).pack(pady=8)
        
        legends = [
            ("🟢 Service Center", self.colors["center"]),
            ("🟡 Covered by Center", self.colors["covered"]),
            ("🔵 Uncovered Node", self.colors["uncovered"]),
            ("🔴 Processing", self.colors["processing"])
        ]
        
        for text, color in legends:
            row = tk.Frame(legend_frame, bg=self.colors["surface"])
            row.pack(fill=tk.X, padx=10, pady=3)
            tk.Canvas(row, width=18, height=18, bg=color, highlightthickness=0,
                     relief="flat").pack(side=tk.LEFT, padx=5)
            tk.Label(row, text=text, font=("Arial", 9),
                    bg=self.colors["surface"], fg=self.colors["text"]).pack(side=tk.LEFT)
        
        # Stats with better formatting
        stats_frame = tk.Frame(parent, bg=self.colors["card"], relief="flat")
        stats_frame.pack(fill=tk.X, padx=15, pady=10)
        
        tk.Label(stats_frame, text="📊 Statistics", font=("Arial", 10, "bold"),
                 bg=self.colors["card"], fg=self.colors["accent"]).pack(anchor="w", pady=5)
        
        self.stats_labels = {}
        stats_data = [
            ("Total Nodes:", "accent"),
            ("Tree Depth:", "accent"),
            ("Centers Used:", "success"),
            ("Result:", "success")
        ]
        
        for stat, color_key in stats_data:
            frame = tk.Frame(stats_frame, bg=self.colors["card"])
            frame.pack(fill=tk.X, pady=3)
            tk.Label(frame, text=stat, font=("Arial", 9, "bold"),
                     bg=self.colors["card"], fg=self.colors["text"],
                     width=14, anchor="w").pack(side=tk.LEFT)
            lbl = tk.Label(frame, text="--", font=("Consolas", 11, "bold"),
                          bg=self.colors["card"], fg=self.colors[color_key])
            lbl.pack(side=tk.RIGHT)
            self.stats_labels[stat] = lbl

    def _setup_visualization(self, parent):
        # Title
        tk.Label(parent, text="🌳 Tree Visualization", font=("Arial", 14, "bold"),
                 bg=self.colors["bg"], fg=self.colors["accent"]).pack(pady=(0, 10))
        
        # Canvas with frame for border effect
        canvas_frame = tk.Frame(parent, bg=self.colors["border"], relief="solid", bd=2)
        canvas_frame.pack(fill=tk.BOTH, expand=True)
        
        self.canvas = tk.Canvas(canvas_frame, bg=self.colors["canvas_bg"], 
                                highlightthickness=0, cursor="hand2")
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        
        # Bind mouse hover and scroll events
        self.canvas.bind("<Motion>", self._on_canvas_motion)
        self.canvas.bind("<Leave>", self._on_canvas_leave)
        self.canvas.bind("<MouseWheel>", self._on_canvas_scroll)
        self.canvas.bind("<Button-4>", self._on_canvas_scroll)  # Linux scroll up
        self.canvas.bind("<Button-5>", self._on_canvas_scroll)  # Linux scroll down
        
        # Status
        self.status_label = tk.Label(parent, 
                                     text="💡 Tip: Press SPACE to run, ESC to stop, R to reset | Hover over nodes to see details",
                                     font=("Arial", 9), bg=self.colors["bg"],
                                     fg=self.colors["text"], pady=8)
        self.status_label.pack(pady=5)
        
        # Info tooltip
        self.info_label = tk.Label(parent, text="", font=("Consolas", 9, "bold"),
                                   bg=self.colors["surface"], fg=self.colors["warning"],
                                   padx=10, pady=5, relief="flat")
        self.info_label.pack(fill="x", padx=5, pady=(0, 5))

    def _setup_steps_panel(self, parent):
        # Title
        tk.Label(parent, text="📝 Algorithm Steps", font=("Arial", 14, "bold"),
                 bg=self.colors["card"], fg=self.colors["accent"]).pack(pady=15)
        
        # Algorithm explanation
        algo_frame = tk.Frame(parent, bg=self.colors["surface"])
        algo_frame.pack(fill=tk.X, padx=15, pady=5)
        
        tk.Label(algo_frame, text="DP Recurrence:", font=("Arial", 9, "bold"),
                 bg=self.colors["surface"], fg=self.colors["warning"]).pack(pady=5, anchor="w", padx=5)
        
        formulas = [
            "place[n] = 1 + min(L) + min(R)",
            "don't[n] = place[L] + place[R]",
            "Answer = min(place, don't)"
        ]
        for f in formulas:
            tk.Label(algo_frame, text=f, font=("Consolas", 9),
                     bg=self.colors["surface"], fg=self.colors["text"]).pack(anchor="w", padx=10)
        
        tk.Label(algo_frame, text="", bg=self.colors["surface"]).pack(pady=2)
        
        # Steps log
        tk.Label(parent, text="Execution Log:", font=("Arial", 10, "bold"),
                 bg=self.colors["card"], fg=self.colors["text"]).pack(anchor="w", padx=15, pady=(10, 5))
        
        # Scrollable text for steps
        log_container = tk.Frame(parent, bg=self.colors["card"])
        log_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=5)
        
        self.log_text = tk.Text(log_container, bg=self.colors["surface"], 
                                fg=self.colors["text"], font=("Consolas", 9),
                                wrap=tk.WORD, relief="flat", height=20)
        scrollbar = ttk.Scrollbar(log_container, orient="vertical", 
                                  command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=scrollbar.set)
        
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Configure tags for colored text
        self.log_text.tag_configure("processing", foreground=self.colors["processing"])
        self.log_text.tag_configure("center", foreground=self.colors["center"])
        self.log_text.tag_configure("covered", foreground=self.colors["covered"])
        self.log_text.tag_configure("info", foreground=self.colors["accent"])
        self.log_text.tag_configure("result", foreground=self.colors["success"], 
                                    font=("Consolas", 10, "bold"))

    def _update_speed_label(self, *args):
        self.speed_label.config(text=f"{self.speed_var.get():.1f}s delay")

    def _on_preset_change(self, selection):
        if selection == "Linear Chain":
            self._create_linear_tree()
        elif selection == "Balanced Binary":
            self._create_balanced_tree()
        elif selection == "Left Skewed":
            self._create_left_skewed_tree()
        elif selection == "Full Binary":
            self._create_full_binary_tree()
        elif selection == "Custom (Click)":
            self.status_label.config(text="Click on canvas to build custom tree (not implemented yet)")
        self.draw_tree()
        self._update_stats()

    def _create_default_tree(self):
        self._create_linear_tree()
        self.draw_tree()
        self._update_stats()

    def _create_linear_tree(self):
        """Linear chain: 0 -> 0 -> 0 -> 0 -> 0"""
        self.root_node = TreeNode(0, name="A")
        self.root_node.left = TreeNode(0, name="B")
        self.root_node.left.left = TreeNode(0, name="C")
        self.root_node.left.left.left = TreeNode(0, name="D")
        self.root_node.left.left.left.right = TreeNode(0, name="E")

    def _create_balanced_tree(self):
        """Balanced binary tree with 7 nodes"""
        self.root_node = TreeNode(0, name="A")
        self.root_node.left = TreeNode(0, name="B")
        self.root_node.right = TreeNode(0, name="C")
        self.root_node.left.left = TreeNode(0, name="D")
        self.root_node.left.right = TreeNode(0, name="E")
        self.root_node.right.left = TreeNode(0, name="F")
        self.root_node.right.right = TreeNode(0, name="G")

    def _create_left_skewed_tree(self):
        """Left-skewed tree"""
        self.root_node = TreeNode(0, name="A")
        current = self.root_node
        for i, name in enumerate(["B", "C", "D", "E"]):
            current.left = TreeNode(0, name=name)
            current = current.left

    def _create_full_binary_tree(self):
        """Full binary tree with 15 nodes"""
        self.root_node = TreeNode(0, name="A")
        self.root_node.left = TreeNode(0, name="B")
        self.root_node.right = TreeNode(0, name="C")
        self.root_node.left.left = TreeNode(0, name="D")
        self.root_node.left.right = TreeNode(0, name="E")
        self.root_node.right.left = TreeNode(0, name="F")
        self.root_node.right.right = TreeNode(0, name="G")
        self.root_node.left.left.left = TreeNode(0, name="H")
        self.root_node.left.left.right = TreeNode(0, name="I")
        self.root_node.left.right.left = TreeNode(0, name="J")
        self.root_node.left.right.right = TreeNode(0, name="K")
        self.root_node.right.left.left = TreeNode(0, name="L")
        self.root_node.right.left.right = TreeNode(0, name="M")
        self.root_node.right.right.left = TreeNode(0, name="N")
        self.root_node.right.right.right = TreeNode(0, name="O")

    def generate_random_tree(self):
        """Generate a random tree structure"""
        import random
        
        depth = random.randint(3, 5)
        names = iter("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
        
        def build_random(d):
            if d == 0 or random.random() < 0.3:
                return None
            try:
                name = next(names)
            except StopIteration:
                return None
            node = TreeNode(0, name=name)
            if d > 1:
                if random.random() > 0.3:
                    node.left = build_random(d - 1)
                if random.random() > 0.3:
                    node.right = build_random(d - 1)
            return node
        
        self.root_node = build_random(depth)
        if not self.root_node:
            self.root_node = TreeNode(0, name="A")
        
        self.reset_tree()
        self._update_stats()

    def draw_tree(self):
        self.canvas.delete("all")
        if not self.root_node:
            return
        
        self.node_coords = {}
        self.canvas.update()
        width = self.canvas.winfo_width() or 800
        height = self.canvas.winfo_height() or 500
        
        self._draw_node(self.root_node, width // 2, 50, width // 4)

    def _draw_node(self, node, x, y, x_offset):
        if not node:
            return
        
        # Draw children lines first (so they're behind nodes)
        if node.left:
            child_x = x - x_offset
            child_y = y + 80
            self.canvas.create_line(x, y, child_x, child_y, 
                                   fill=self.colors["border"], width=2)
            self._draw_node(node.left, child_x, child_y, max(x_offset // 2, 30))
        
        if node.right:
            child_x = x + x_offset
            child_y = y + 80
            self.canvas.create_line(x, y, child_x, child_y,
                                   fill=self.colors["border"], width=2)
            self._draw_node(node.right, child_x, child_y, max(x_offset // 2, 30))
        
        # Determine node color
        if node.processing:
            color = self.colors["processing"]
        elif node.center:
            color = self.colors["center"]
        elif node.covered:
            color = self.colors["covered"]
        else:
            color = self.colors["uncovered"]
        
        # Draw node circle with shadow effect
        r = self.node_radius
        shadow_offset = 2
        self.canvas.create_oval(x - r + shadow_offset, y - r + shadow_offset, 
                               x + r + shadow_offset, y + r + shadow_offset,
                               fill=self.colors["border"], outline="", width=0)
        
        circle = self.canvas.create_oval(x - r, y - r, x + r, y + r,
                                         fill=color, outline="white", width=2)
        
        # Draw node label
        label = "★" if node.center else node.name
        text_color = "white" if node.center or node.processing else self.colors["canvas_bg"]
        self.canvas.create_text(x, y, text=label, font=("Arial", 13, "bold"),
                               fill=text_color)
        
        # Draw DP values if calculated
        if node.dp_placed > 0 or node.dp_not_placed > 0:
            dp_text = f"P:{node.dp_placed} N:{node.dp_not_placed}"
            self.canvas.create_text(x, y + r + 15, text=dp_text,
                                   font=("Arial", 8), fill=self.colors["warning"])
        
        # Store for click and hover handling
        self.node_coords[circle] = (node, x, y, r)
        self.canvas.tag_bind(circle, "<Button-1>", self.toggle_center)

    def toggle_center(self, event):
        if self.is_running:
            return
        clicked = self.canvas.find_closest(event.x, event.y)[0]
        if clicked in self.node_coords:
            node, x, y, r = self.node_coords[clicked]
            node.center = not node.center
            node.covered = node.center
            self.draw_tree()
            self._update_stats()
            self.info_label.config(text=f"✓ Toggled node {node.name} - Center: {'Yes ★' if node.center else 'No'}")
    
    def _on_canvas_motion(self, event):
        """Handle mouse motion for hover effects"""
        items = self.canvas.find_overlapping(event.x - 5, event.y - 5, 
                                            event.x + 5, event.y + 5)
        if items and items[0] in self.node_coords:
            node, x, y, r = self.node_coords[items[0]]
            self.hover_node = node
            # Update info label with node details
            status = "Service Center ★" if node.center else "Regular Node"
            dp_info = f" | Place: {node.dp_placed}, Don't: {node.dp_not_placed}" if node.dp_placed > 0 else ""
            self.info_label.config(text=f"Node {node.name}: {status}{dp_info} | Click to toggle")
        else:
            self.hover_node = None
            self.info_label.config(text="")
    
    def _on_canvas_leave(self, event):
        """Clear hover info when mouse leaves canvas"""
        self.hover_node = None
        self.info_label.config(text="")
    
    def _on_canvas_scroll(self, event):
        """Handle mouse wheel scrolling for zoom (optional enhancement)"""
        # Placeholder for zoom functionality
        pass

    def run_animation(self):
        if self.is_running:
            return
        
        self.is_running = True
        self.stop_requested = False
        self.run_btn.state(['disabled'])
        self.stop_btn.state(['!disabled'])
        
        # Clear log
        self.log_text.delete(1.0, tk.END)
        self.log_text.insert(tk.END, "Starting DP algorithm...\n\n", "info")
        
        def animate():
            self.root.after(0, self.draw_tree)
        
        def step_callback(message, tag):
            def update():
                self.log_text.insert(tk.END, message + "\n", tag)
                self.log_text.see(tk.END)
            self.root.after(0, update)
        
        def task():
            try:
                self.reset_tree()
                time.sleep(0.3)
                
                delay = self.speed_var.get()
                dont_place, place_here = min_service_centers_dp(
                    self.root_node, animate, delay, step_callback
                )
                
                if not self.stop_requested:
                    result = min(dont_place, place_here)
                    self.root.after(0, lambda: self._on_complete(result))
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Error", str(e)))
            finally:
                self.root.after(0, self._reset_buttons)
        
        threading.Thread(target=task, daemon=True).start()

    def _on_complete(self, result):
        self.log_text.insert(tk.END, f"\n{'='*30}\n", "info")
        self.log_text.insert(tk.END, f"✅ RESULT: {result} service centers needed\n", "result")
        self.log_text.insert(tk.END, f"Total centers placed: {count_centers(self.root_node)}\n", "result")
        self.log_text.see(tk.END)
        
        self.stats_labels["Result:"].config(text=f"{result} centers")
        self.stats_labels["Centers Used:"].config(text=str(count_centers(self.root_node)))
        
        self.status_label.config(text=f"✅ Complete! Minimum {result} service centers required. Press SPACE to run again.")
        self.info_label.config(text="Animation finished - Click nodes to adjust or load a new preset")

    def _reset_buttons(self):
        self.is_running = False
        self.run_btn.state(['!disabled'])
        self.stop_btn.state(['disabled'])

    def stop_animation(self):
        self.stop_requested = True
        self.status_label.config(text="⏹️ Animation stopped.")

    def reset_tree(self):
        def reset(node):
            if node:
                node.center = False
                node.covered = False
                node.processing = False
                node.dp_placed = 0
                node.dp_not_placed = 0
                reset(node.left)
                reset(node.right)
        
        reset(self.root_node)
        self.draw_tree()
        self._update_stats()
        self.log_text.delete(1.0, tk.END)
        self.status_label.config(text="Tree reset. Ready to run. Press SPACE to start.")
        self.info_label.config(text="")

    def _update_stats(self):
        if self.root_node:
            self.stats_labels["Total Nodes:"].config(text=str(get_node_count(self.root_node)))
            self.stats_labels["Tree Depth:"].config(text=str(get_tree_depth(self.root_node)))
            self.stats_labels["Centers Used:"].config(text=str(count_centers(self.root_node)))
        else:
            for lbl in self.stats_labels.values():
                lbl.config(text="--")

# -------------------------------
# Launch Application
# -------------------------------
if __name__ == "__main__":
    TreeGUI()