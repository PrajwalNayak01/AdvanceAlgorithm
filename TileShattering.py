"""
Strategic Tile Shatter — Burst Balloons / Dynamic Programming Game
=================================================================
Problem: Burst tiles (burst-balloons variant) to maximize score using DP-optimal strategy

Purpose: Interactive game + DP matrix visualizer to teach optimal substructure and reconstruction

Features:
- Input tile values and play interactive shattering
- DP computation (nums, dp, order) and visual heatmap of subproblems
- Interactive tile shatter with preview, animations and move history
- Highlights DP cells related to each player move and shows optimal order
- Scores: current vs optimal, completion feedback and hints
- Exportable DP matrix snapshot for report inclusion
- Responsive UI: auto-scales to screen size with proportional fonts and spacing
"""



import tkinter as tk
from tkinter import messagebox
import math

# --- Constants & Styling ---
COLORS = {
    "bg": "#0f0f1e",
    "card": "#1a1a2e",
    "tile": "#00d4ff",
    "tile_hover": "#00b8cc",
    "text": "#e6eef8",
    "accent": "#ff006e",
    "accent2": "#fab387",
    "dp_cell": "#262833",
    "dp_highlight": "#a6e3a1",
    "success": "#00ff88",
    "warning": "#ffb703",
    "surface": "#2a2a3e",
    "border": "#404060"
}
class TileShatterGame:
    def __init__(self, root):
        self.root = root
        self.root.title("🎮 Strategic Tile Shatter")
        
        # Responsive window sizing
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        
        # Use 80% of screen, but keep reasonable minimums
        win_w = max(1000, int(screen_w * 0.80))
        win_h = max(750, int(screen_h * 0.80))
        
        self.root.geometry(f"{win_w}x{win_h}")
        self.root.configure(bg=COLORS["bg"])
        
        # Scaling relative to base 1100 width
        self.scale_factor = win_w / 1100.0
        
        self.nums = []
        self.dp = []
        self.order = []
        self.current_score = 0
        self.optimal_score = 0
        self.active_indices = []
        self.move_history = []
        self.dp_labels = []
        
        self._setup_ui()
    
    def _fs(self, base_size):
        """Calculate responsive font size"""
        return max(8, int(base_size * self.scale_factor))
    
    def _fp(self, base_pad):
        """Calculate responsive padding"""
        return max(2, int(base_pad * self.scale_factor))
    
    def _fw(self, base_width):
        """Calculate responsive width"""
        return max(200, int(base_width * self.scale_factor))

    def _setup_ui(self):
        # Header with gradient effect frame
        header = tk.Frame(self.root, bg=COLORS["card"], relief="flat", bd=0)
        header.pack(fill="x", pady=self._fp(15), padx=self._fp(15))
        
        inner_header = tk.Frame(header, bg=COLORS["card"])
        inner_header.pack(padx=self._fp(20), pady=self._fp(15))
        
        tk.Label(inner_header, text="🎮 STRATEGIC TILE SHATTER", 
                 font=("Helvetica", self._fs(28), "bold"), 
                 fg=COLORS["accent"], bg=COLORS["card"]).pack()
        tk.Label(inner_header, text="Burst tiles strategically to maximize your score!", 
                 font=("Helvetica", self._fs(12)), 
                 fg=COLORS["text"], bg=COLORS["card"]).pack(pady=(self._fp(5), 0))

        # Separator
        tk.Frame(self.root, bg=COLORS["border"], height=1).pack(fill="x", pady=self._fp(5))

        # Input Area with improved styling
        input_frame = tk.Frame(self.root, bg=COLORS["bg"])
        input_frame.pack(pady=self._fp(15))
        
        input_card = tk.Frame(input_frame, bg=COLORS["card"], relief="flat")
        input_card.pack(padx=self._fp(15), pady=self._fp(10))
        
        input_inner = tk.Frame(input_card, bg=COLORS["card"])
        input_inner.pack(padx=self._fp(20), pady=self._fp(15))
        
        tk.Label(input_inner, text="📥 Tile Values:", font=("Consolas", self._fs(12), "bold"), 
                 fg=COLORS["accent2"], bg=COLORS["card"]).pack(side="left", padx=self._fp(5))
        
        entry_font = ("Consolas", self._fs(14))
        entry_width = max(20, int(35 * self.scale_factor))
        self.entry = tk.Entry(input_inner, font=entry_font, width=entry_width,
                              bg=COLORS["surface"], fg=COLORS["text"],
                              insertbackground=COLORS["tile"], relief="flat", bd=2,
                              highlightthickness=1, highlightcolor=COLORS["tile"],
                              highlightbackground=COLORS["border"])
        self.entry.pack(side="left", padx=self._fp(10), ipady=self._fp(6))
        self.entry.insert(0, "3 1 5 8")
        self.entry.bind("<Return>", lambda e: self.start_game())

        btn_frame = tk.Frame(input_inner, bg=COLORS["card"])
        btn_frame.pack(side="left", padx=self._fp(10))
        
        btn_font = ("Helvetica", self._fs(11), "bold")
        
        self.start_btn = tk.Button(btn_frame, text="▶ START", command=self.start_game,
                                   font=btn_font, bg=COLORS["tile"],
                                   fg=COLORS["bg"], activebackground=COLORS["tile_hover"],
                                   relief="flat", padx=self._fp(15), pady=self._fp(5),
                                   cursor="hand2", bd=0)
        self.start_btn.pack(side="left", padx=self._fp(3))
        
        self.reset_btn = tk.Button(btn_frame, text="↻ RESET", command=self.reset_game,
                                   font=btn_font, bg=COLORS["warning"],
                                   fg=COLORS["bg"], activebackground=COLORS["accent2"],
                                   relief="flat", padx=self._fp(15), pady=self._fp(5),
                                   cursor="hand2", bd=0)
        self.reset_btn.pack(side="left", padx=self._fp(3))

        # Score Display with cards
        score_frame = tk.Frame(self.root, bg=COLORS["bg"])
        score_frame.pack(pady=self._fp(12), fill="x", padx=self._fp(15))
        
        # Score card 1
        score_card1 = tk.Frame(score_frame, bg=COLORS["card"], relief="flat")
        score_card1.pack(side="left", padx=self._fp(8), fill="both", expand=True)
        score_inner1 = tk.Frame(score_card1, bg=COLORS["card"])
        score_inner1.pack(padx=self._fp(15), pady=self._fp(10))
        
        tk.Label(score_inner1, text="YOUR SCORE", font=("Consolas", self._fs(10), "bold"),
                 fg=COLORS["accent2"], bg=COLORS["card"]).pack()
        self.score_label = tk.Label(score_inner1, text="0",
                                    font=("Consolas", self._fs(24), "bold"),
                                    fg=COLORS["success"], bg=COLORS["card"])
        self.score_label.pack()
        
        # Score card 2
        score_card2 = tk.Frame(score_frame, bg=COLORS["card"], relief="flat")
        score_card2.pack(side="left", padx=self._fp(8), fill="both", expand=True)
        score_inner2 = tk.Frame(score_card2, bg=COLORS["card"])
        score_inner2.pack(padx=self._fp(15), pady=self._fp(10))
        
        tk.Label(score_inner2, text="OPTIMAL SCORE", font=("Consolas", self._fs(10), "bold"),
                 fg=COLORS["accent2"], bg=COLORS["card"]).pack()
        self.optimal_label = tk.Label(score_inner2, text="0",
                                      font=("Consolas", self._fs(24), "bold"),
                                      fg=COLORS["tile"], bg=COLORS["card"])
        self.optimal_label.pack()
        
        # Status card 3
        score_card3 = tk.Frame(score_frame, bg=COLORS["card"], relief="flat")
        score_card3.pack(side="left", padx=self._fp(8), fill="both", expand=True)
        score_inner3 = tk.Frame(score_card3, bg=COLORS["card"])
        score_inner3.pack(padx=self._fp(15), pady=self._fp(10))
        
        tk.Label(score_inner3, text="STATUS", font=("Consolas", self._fs(10), "bold"),
                 fg=COLORS["accent2"], bg=COLORS["card"]).pack()
        self.status_label = tk.Label(score_inner3, text="Ready",
                                     font=("Consolas", self._fs(12), "bold"),
                                     fg=COLORS["success"], bg=COLORS["card"])
        self.status_label.pack()

        # Points Preview
        self.preview_label = tk.Label(self.root, text="💡 Click a tile to see points!",
                                      font=("Consolas", self._fs(11)),
                                      fg=COLORS["warning"], bg=COLORS["bg"])
        self.preview_label.pack(pady=self._fp(5))

        # Game Canvas
        canvas_h = max(140, int(180 * self.scale_factor))
        canvas_frame = tk.Frame(self.root, bg=COLORS["surface"], relief="flat")
        canvas_frame.pack(fill="x", padx=self._fp(15), pady=self._fp(10))
        
        self.canvas = tk.Canvas(canvas_frame, height=canvas_h, bg=COLORS["surface"],
                               highlightthickness=1, highlightcolor=COLORS["border"])
        self.canvas.pack(fill="both", expand=True, padx=self._fp(5), pady=self._fp(5))

        # Move History with better styling
        history_frame = tk.Frame(self.root, bg=COLORS["card"], relief="flat")
        history_frame.pack(fill="x", padx=self._fp(15), pady=self._fp(10))
        
        history_inner = tk.Frame(history_frame, bg=COLORS["card"])
        history_inner.pack(padx=self._fp(15), pady=self._fp(10), fill="x")
        
        tk.Label(history_inner, text="📋 Move History:", font=("Consolas", self._fs(10), "bold"),
                 fg=COLORS["accent2"], bg=COLORS["card"]).pack(anchor="w")
        
        wrap_w = max(400, int(900 * self.scale_factor))
        self.history_label = tk.Label(history_inner, text="No moves yet",
                                      font=("Consolas", self._fs(9)),
                                      fg=COLORS["tile"], bg=COLORS["card"],
                                      wraplength=wrap_w, justify="left")
        self.history_label.pack(anchor="w", pady=self._fp(5))

        # DP Matrix Section with header
        dp_header_frame = tk.Frame(self.root, bg=COLORS["bg"])
        dp_header_frame.pack(fill="x", padx=self._fp(15), pady=(self._fp(15), self._fp(5)))
        
        tk.Label(dp_header_frame, text="📊 DP Matrix (Optimal Solutions)",
                 font=("Helvetica", self._fs(13), "bold"),
                 fg=COLORS["accent"], bg=COLORS["bg"]).pack(anchor="w")

        # Scrollable DP Matrix Container
        matrix_container = tk.Frame(self.root, bg=COLORS["bg"])
        matrix_container.pack(fill="both", expand=True, padx=self._fp(15), pady=self._fp(10))
        
        self.matrix_canvas = tk.Canvas(matrix_container, bg=COLORS["surface"],
                                       highlightthickness=0)
        scrollbar_y = tk.Scrollbar(matrix_container, orient="vertical",
                                   command=self.matrix_canvas.yview)
        scrollbar_x = tk.Scrollbar(matrix_container, orient="horizontal",
                                   command=self.matrix_canvas.xview)
        
        self.matrix_frame = tk.Frame(self.matrix_canvas, bg=COLORS["surface"])
        
        self.matrix_canvas.configure(yscrollcommand=scrollbar_y.set,
                                     xscrollcommand=scrollbar_x.set)
        
        scrollbar_y.pack(side="right", fill="y")
        scrollbar_x.pack(side="bottom", fill="x")
        self.matrix_canvas.pack(side="left", fill="both", expand=True)
        
        self.matrix_window = self.matrix_canvas.create_window((0, 0), window=self.matrix_frame, anchor="nw")
        self.matrix_frame.bind("<Configure>", self._on_frame_configure)

    def _on_frame_configure(self, event):
        self.matrix_canvas.configure(scrollregion=self.matrix_canvas.bbox("all"))

    def calculate_dp(self, multipliers):
        """Classic Burst Balloons DP Algorithm"""
        nums = [1] + multipliers + [1]
        n = len(nums)
        dp = [[0] * n for _ in range(n)]
        order = [[-1] * n for _ in range(n)]

        for length in range(2, n):
            for left in range(n - length):
                right = left + length
                for k in range(left + 1, right):
                    val = dp[left][k] + nums[left] * nums[k] * nums[right] + dp[k][right]
                    if val > dp[left][right]:
                        dp[left][right] = val
                        order[left][right] = k
        
        return nums, dp, order

    def get_optimal_order(self, left, right):
        """Reconstruct the optimal bursting order"""
        if right - left <= 1:
            return []
        k = self.order[left][right]
        if k == -1:
            return []
        return self.get_optimal_order(left, k) + self.get_optimal_order(k, right) + [k]

    def start_game(self):
        try:
            raw_input = self.entry.get().strip().split()
            if not raw_input:
                messagebox.showwarning("Warning", "Please enter tile values.")
                return
                
            multipliers = [int(x) for x in raw_input]
            if len(multipliers) < 1:
                messagebox.showwarning("Warning", "Enter at least one tile value.")
                return
            if any(m < 0 for m in multipliers):
                messagebox.showwarning("Warning", "Please enter non-negative integers.")
                return
            
            self.nums, self.dp, self.order = self.calculate_dp(multipliers)
            self.active_indices = list(range(1, len(self.nums) - 1))
            self.current_score = 0
            self.optimal_score = self.dp[0][len(self.nums) - 1]
            self.move_history = []
            
            self.score_label.config(text="0")
            self.optimal_label.config(text=f"{self.optimal_score}")
            self.status_label.config(text="Ready", fg=COLORS["success"])
            self.preview_label.config(text="💡 Click a tile to shatter it!")
            self.history_label.config(text="No moves yet")
            
            self.draw_tiles()
            self.draw_matrix()
            
        except ValueError:
            messagebox.showerror("Error", "Please enter valid integers separated by spaces.")

    def reset_game(self):
        """Reset to replay with same numbers"""
        if not self.nums:
            return
        self.active_indices = list(range(1, len(self.nums) - 1))
        self.current_score = 0
        self.move_history = []
        
        self.score_label.config(text="0")
        self.status_label.config(text="Ready", fg=COLORS["success"])
        self.preview_label.config(text="💡 Click a tile to shatter it!")
        self.history_label.config(text="No moves yet")
        
        self.draw_tiles()
        self.draw_matrix()

    def draw_tiles(self):
        self.canvas.delete("all")
        self.root.update_idletasks()
        width = self.canvas.winfo_width()
        if width <= 1:
            width = 1000
        
        n = len(self.active_indices)
        if n == 0:
            self.canvas.create_text(width/2, 90, text="🎉 All tiles shattered!",
                                    font=("Helvetica", self._fs(18), "bold"),
                                    fill=COLORS["success"])
            self._check_game_complete()
            return

        tile_w = min(100, max(60, (width - 100) // n - 10))
        gap = 15
        total_w = n * tile_w + (n - 1) * gap
        start_x = (width - total_w) / 2

        # Draw boundary indicators
        self.canvas.create_text(start_x - 40, 90, text="[1]",
                               font=("Consolas", self._fs(11), "bold"),
                               fill=COLORS["dp_cell"])
        self.canvas.create_text(start_x + total_w + 40, 90, text="[1]",
                               font=("Consolas", self._fs(11), "bold"),
                               fill=COLORS["dp_cell"])

        for i, idx in enumerate(self.active_indices):
            x1 = start_x + i * (tile_w + gap)
            y1 = 40
            x2 = x1 + tile_w
            y2 = y1 + 100
            
            tag = f"tile_{idx}"
            
            # Draw shadow
            self.canvas.create_rectangle(x1 + 3, y1 + 3, x2 + 3, y2 + 3,
                                        fill=COLORS["border"], outline="", tags=tag)
            
            # Draw tile with border
            self.canvas.create_rectangle(x1, y1, x2, y2, fill=COLORS["tile"],
                                        outline=COLORS["tile_hover"], width=2, tags=tag)
            
            # Draw value
            self.canvas.create_text((x1 + x2) / 2, (y1 + y2) / 2,
                                   text=str(self.nums[idx]),
                                   font=("Helvetica", self._fs(16), "bold"),
                                   fill=COLORS["bg"], tags=tag)
            
            # Bind events
            self.canvas.tag_bind(tag, "<Button-1>", lambda e, idx=idx: self.shatter(idx))
            self.canvas.tag_bind(tag, "<Enter>", lambda e, idx=idx: self._on_tile_hover(idx))
            self.canvas.tag_bind(tag, "<Leave>", lambda e, idx=idx: self._on_tile_leave(idx))

    def _on_tile_hover(self, idx):
        curr_pos = self.active_indices.index(idx)
        left_val = self.nums[self.active_indices[curr_pos - 1]] if curr_pos > 0 else 1
        right_val = self.nums[self.active_indices[curr_pos + 1]] if curr_pos < len(self.active_indices) - 1 else 1
        points = left_val * self.nums[idx] * right_val
        
        self.preview_label.config(text=f"💥 {left_val} × {self.nums[idx]} × {right_val} = +{points} points")
        
        tag = f"tile_{idx}"
        self.canvas.itemconfig(tag, fill=COLORS["tile_hover"])

    def _on_tile_leave(self, idx):
        tag = f"tile_{idx}"
        self.canvas.itemconfig(tag, fill=COLORS["tile"])
        self.preview_label.config(text="💡 Click a tile to shatter it!")

    def shatter(self, idx):
        if idx not in self.active_indices:
            return
            
        curr_pos = self.active_indices.index(idx)
        
        left_val = self.nums[self.active_indices[curr_pos - 1]] if curr_pos > 0 else 1
        right_val = self.nums[self.active_indices[curr_pos + 1]] if curr_pos < len(self.active_indices) - 1 else 1
        
        points = left_val * self.nums[idx] * right_val
        self.current_score += points
        
        move_str = f"[{self.nums[idx]}] → {left_val}×{self.nums[idx]}×{right_val}={points}"
        self.move_history.append(move_str)
        
        self.score_label.config(text=f"{self.current_score}")
        self.history_label.config(text=" → ".join(self.move_history))
        
        self._animate_shatter(idx)
        self.active_indices.pop(curr_pos)
        
        self.root.after(150, self.draw_tiles)
        self.highlight_matrix(idx)

    def _animate_shatter(self, idx):
        """Simple shatter animation"""
        tag = f"tile_{idx}"
        self.canvas.itemconfig(tag, fill=COLORS["accent"])
        self.root.update()

    def _check_game_complete(self):
        """Check if game is complete and show result"""
        if len(self.active_indices) == 0:
            if self.current_score == self.optimal_score:
                self.status_label.config(text="🏆 PERFECT!", fg=COLORS["success"])
                self.preview_label.config(text="You found the optimal solution!")
            else:
                diff = self.optimal_score - self.current_score
                pct = (self.current_score / self.optimal_score * 100) if self.optimal_score > 0 else 0
                self.status_label.config(text=f"{pct:.0f}% Optimal", fg=COLORS["warning"])
                
                optimal_order = self.get_optimal_order(0, len(self.nums) - 1)
                optimal_values = [self.nums[k] for k in optimal_order]
                self.preview_label.config(text=f"💡 Optimal: {' → '.join(map(str, optimal_values))}")

    def draw_matrix(self):
        for widget in self.matrix_frame.winfo_children():
            widget.destroy()
        
        self.dp_labels = []
        n = len(self.nums)
        max_val = self.dp[0][n - 1] if self.dp[0][n - 1] > 0 else 1
        
        cell_font = ("Consolas", self._fs(8))
        header_font = ("Consolas", self._fs(9), "bold")
        
        # Column headers
        tk.Label(self.matrix_frame, text="", width=4, bg=COLORS["surface"]).grid(row=0, column=0)
        for j in range(n):
            header_text = f"{self.nums[j]}" if j < n else ""
            tk.Label(self.matrix_frame, text=header_text, font=header_font,
                    bg=COLORS["surface"], fg=COLORS["accent2"], width=6).grid(row=0, column=j + 1)
        
        for i in range(n):
            row_labels = []
            tk.Label(self.matrix_frame, text=f"{self.nums[i]}", font=header_font,
                    bg=COLORS["surface"], fg=COLORS["accent2"], width=4).grid(row=i + 1, column=0)
            
            for j in range(n):
                val = self.dp[i][j]
                
                if j <= i:
                    bg_color = COLORS["surface"]
                    text = ""
                else:
                    intensity = int((val / max_val) * 180) if val > 0 else 0
                    r = 80 + min(intensity, 100)
                    g = 100 + min(intensity // 3, 80)
                    b = 120 + min(intensity, 80)
                    bg_color = f"#{r:02x}{g:02x}{b:02x}"
                    text = str(val) if val > 0 else "0"
                
                lbl = tk.Label(self.matrix_frame, text=text, font=cell_font,
                              bg=bg_color, fg=COLORS["text"], width=6, height=2,
                              relief="flat", bd=1, highlightthickness=0)
                lbl.grid(row=i + 1, column=j + 1, padx=1, pady=1)
                row_labels.append(lbl)
            
            self.dp_labels.append(row_labels)

    def highlight_matrix(self, idx):
        """Highlight relevant DP cells when a tile is shattered"""
        if not self.dp_labels:
            return
            
        n = len(self.nums)
        max_val = self.dp[0][n - 1] if self.dp[0][n - 1] > 0 else 1
        
        for i in range(n):
            for j in range(n):
                if j > i and self.dp_labels[i][j].cget("text"):
                    val = self.dp[i][j]
                    intensity = int((val / max_val) * 180) if val > 0 else 0
                    r = 80 + min(intensity, 100)
                    g = 100 + min(intensity // 3, 80)
                    b = 120 + min(intensity, 80)
                    self.dp_labels[i][j].configure(bg=f"#{r:02x}{g:02x}{b:02x}")
        
        # Highlight cells involving this index
        for i in range(n):
            for j in range(n):
                if j > i and i < idx < j:
                    self.dp_labels[i][j].configure(bg=COLORS["dp_highlight"])
        
        self.root.after(800, self.draw_matrix)


if __name__ == "__main__":
    root = tk.Tk()
    app = TileShatterGame(root)
    root.mainloop()