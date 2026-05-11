import tkinter as tk
from tkinter import ttk, messagebox
import random


PATTERNS = {
    "Glider": [(0, 1), (1, 2), (2, 0), (2, 1), (2, 2)],
    "Blinker": [(0, 0), (0, 1), (0, 2)],
    "Toad": [(0, 1), (0, 2), (0, 3), (1, 0), (1, 1), (1, 2)],
    "Beacon": [(0, 0), (0, 1), (1, 0), (1, 1), (2, 2), (2, 3), (3, 2), (3, 3)],
    "Pulsar": [
        (0, 2), (0, 3), (0, 4), (0, 8), (0, 9), (0, 10),
        (2, 0), (2, 5), (2, 7), (2, 12),
        (3, 0), (3, 5), (3, 7), (3, 12),
        (4, 0), (4, 5), (4, 7), (4, 12),
        (5, 2), (5, 3), (5, 4), (5, 8), (5, 9), (5, 10),
        (7, 2), (7, 3), (7, 4), (7, 8), (7, 9), (7, 10),
        (8, 0), (8, 5), (8, 7), (8, 12),
        (9, 0), (9, 5), (9, 7), (9, 12),
        (10, 0), (10, 5), (10, 7), (10, 12),
        (12, 2), (12, 3), (12, 4), (12, 8), (12, 9), (12, 10),
    ],
    "LWSS (spaceship)": [
        (0, 1), (0, 4),
        (1, 0),
        (2, 0), (2, 4),
        (3, 0), (3, 1), (3, 2), (3, 3),
    ],
    "R-pentomino": [(0, 1), (0, 2), (1, 0), (1, 1), (2, 1)],
    "Acorn": [(0, 1), (1, 3), (2, 0), (2, 1), (2, 4), (2, 5), (2, 6)],
    "Gosper glider gun": [
        (0, 24),
        (1, 22), (1, 24),
        (2, 12), (2, 13), (2, 20), (2, 21), (2, 34), (2, 35),
        (3, 11), (3, 15), (3, 20), (3, 21), (3, 34), (3, 35),
        (4, 0), (4, 1), (4, 10), (4, 16), (4, 20), (4, 21),
        (5, 0), (5, 1), (5, 10), (5, 14), (5, 16), (5, 17), (5, 22), (5, 24),
        (6, 10), (6, 16), (6, 24),
        (7, 11), (7, 15),
        (8, 12), (8, 13),
    ],
}


class GameOfLife:
    def __init__(self, root):
        self.root = root
        self.root.title("Conway's Game of Life")
        self.root.configure(bg="#2b2b2b")

        self.grid_size = 30
        self.cell_size = 20
        self.speed_ms = 100
        self.running = False
        self.generation = 0
        self.grid = [[0] * self.grid_size for _ in range(self.grid_size)]

        self._build_controls()
        self._build_canvas()
        self._draw_grid()

    def _build_controls(self):
        control_frame = tk.Frame(self.root, bg="#2b2b2b", padx=10, pady=10)
        control_frame.pack(side=tk.TOP, fill=tk.X)

        tk.Label(
            control_frame, text="Grid size:", bg="#2b2b2b", fg="white"
        ).grid(row=0, column=0, padx=5, sticky="w")

        self.size_var = tk.IntVar(value=self.grid_size)
        size_slider = tk.Scale(
            control_frame,
            from_=10,
            to=80,
            orient=tk.HORIZONTAL,
            variable=self.size_var,
            command=self._on_size_change,
            bg="#2b2b2b",
            fg="white",
            highlightthickness=0,
            length=200,
        )
        size_slider.grid(row=0, column=1, padx=5)

        tk.Label(
            control_frame, text="Speed (ms):", bg="#2b2b2b", fg="white"
        ).grid(row=0, column=2, padx=5, sticky="w")

        self.speed_var = tk.IntVar(value=self.speed_ms)
        speed_slider = tk.Scale(
            control_frame,
            from_=20,
            to=1000,
            orient=tk.HORIZONTAL,
            variable=self.speed_var,
            command=self._on_speed_change,
            bg="#2b2b2b",
            fg="white",
            highlightthickness=0,
            length=200,
        )
        speed_slider.grid(row=0, column=3, padx=5)

        button_style = {
            "bg": "#d0d0d0",
            "fg": "black",
            "activebackground": "#b0b0b0",
            "activeforeground": "black",
            "highlightbackground": "#d0d0d0",
            "highlightthickness": 0,
            "relief": tk.RAISED,
            "borderwidth": 2,
            "padx": 15,
            "pady": 5,
            "font": ("Arial", 11, "bold"),
        }

        self.start_btn = tk.Button(
            control_frame, text="Start", command=self.start, **button_style
        )
        self.start_btn.grid(row=1, column=0, padx=5, pady=10)

        self.stop_btn = tk.Button(
            control_frame, text="Stop", command=self.stop, **button_style
        )
        self.stop_btn.grid(row=1, column=1, padx=5, pady=10)

        self.init_btn = tk.Button(
            control_frame, text="Initialize", command=self.initialize, **button_style
        )
        self.init_btn.grid(row=1, column=2, padx=5, pady=10)

        self.random_btn = tk.Button(
            control_frame, text="Random", command=self.randomize, **button_style
        )
        self.random_btn.grid(row=1, column=3, padx=5, pady=10)

        self.gen_label = tk.Label(
            control_frame,
            text="Generation: 0",
            bg="#2b2b2b",
            fg="#00ff88",
            font=("Arial", 11, "bold"),
        )
        self.gen_label.grid(row=1, column=4, padx=20, pady=10)

        tk.Label(
            control_frame, text="Pattern:", bg="#2b2b2b", fg="white"
        ).grid(row=2, column=0, padx=5, sticky="w")

        self.pattern_var = tk.StringVar(value="Glider")
        self.pattern_combo = ttk.Combobox(
            control_frame,
            textvariable=self.pattern_var,
            values=list(PATTERNS.keys()),
            state="readonly",
            width=22,
        )
        self.pattern_combo.grid(row=2, column=1, padx=5, pady=5, sticky="w")

        self.place_btn = tk.Button(
            control_frame, text="Place pattern", command=self.place_pattern, **button_style
        )
        self.place_btn.grid(row=2, column=2, padx=5, pady=5)

    def _build_canvas(self):
        canvas_size = self.grid_size * self.cell_size
        self.canvas = tk.Canvas(
            self.root,
            width=canvas_size,
            height=canvas_size,
            bg="#1a1a1a",
            highlightthickness=1,
            highlightbackground="#444",
        )
        self.canvas.pack(padx=10, pady=10)
        self.canvas.bind("<Button-1>", self._on_click)
        self.canvas.bind("<B1-Motion>", self._on_drag)

    def _adjust_cell_size(self):
        max_canvas = 700
        self.cell_size = max(6, min(25, max_canvas // self.grid_size))

    def _draw_grid(self):
        self.canvas.delete("all")
        self._adjust_cell_size()
        canvas_size = self.grid_size * self.cell_size
        self.canvas.config(width=canvas_size, height=canvas_size)

        for r in range(self.grid_size):
            for c in range(self.grid_size):
                x1 = c * self.cell_size
                y1 = r * self.cell_size
                x2 = x1 + self.cell_size
                y2 = y1 + self.cell_size
                color = "#00ff88" if self.grid[r][c] else "#1a1a1a"
                self.canvas.create_rectangle(
                    x1, y1, x2, y2, fill=color, outline="#333"
                )

    def _update_cell(self, r, c):
        x1 = c * self.cell_size
        y1 = r * self.cell_size
        x2 = x1 + self.cell_size
        y2 = y1 + self.cell_size
        color = "#00ff88" if self.grid[r][c] else "#1a1a1a"
        self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="#333")

    def _on_click(self, event):
        if self.running:
            return
        c = event.x // self.cell_size
        r = event.y // self.cell_size
        if 0 <= r < self.grid_size and 0 <= c < self.grid_size:
            self.grid[r][c] = 1 - self.grid[r][c]
            self._update_cell(r, c)

    def _on_drag(self, event):
        if self.running:
            return
        c = event.x // self.cell_size
        r = event.y // self.cell_size
        if 0 <= r < self.grid_size and 0 <= c < self.grid_size:
            if self.grid[r][c] == 0:
                self.grid[r][c] = 1
                self._update_cell(r, c)

    def _on_size_change(self, value):
        if self.running:
            return
        new_size = int(value)
        if new_size != self.grid_size:
            self.grid_size = new_size
            self.grid = [[0] * self.grid_size for _ in range(self.grid_size)]
            self.generation = 0
            self.gen_label.config(text="Generation: 0")
            self._draw_grid()

    def _on_speed_change(self, value):
        self.speed_ms = int(value)

    def _count_neighbors(self, r, c):
        count = 0
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                nr, nc = r + dr, c + dc
                if 0 <= nr < self.grid_size and 0 <= nc < self.grid_size:
                    count += self.grid[nr][nc]
        return count

    def _next_generation(self):
        new_grid = [[0] * self.grid_size for _ in range(self.grid_size)]
        for r in range(self.grid_size):
            for c in range(self.grid_size):
                neighbors = self._count_neighbors(r, c)
                if self.grid[r][c] == 1:
                    new_grid[r][c] = 1 if neighbors in (2, 3) else 0
                else:
                    new_grid[r][c] = 1 if neighbors == 3 else 0
        self.grid = new_grid

    def _step(self):
        if not self.running:
            return
        self._next_generation()
        self.generation += 1
        self.gen_label.config(text=f"Generation: {self.generation}")
        self._draw_grid()
        self.root.after(self.speed_ms, self._step)

    def start(self):
        if not self.running:
            self.running = True
            self._step()

    def stop(self):
        self.running = False

    def initialize(self):
        self.running = False
        self.grid = [[0] * self.grid_size for _ in range(self.grid_size)]
        self.generation = 0
        self.gen_label.config(text="Generation: 0")
        self._draw_grid()

    def place_pattern(self):
        if self.running:
            return
        name = self.pattern_var.get()
        pattern = PATTERNS.get(name)
        if not pattern:
            return

        rows = max(r for r, _ in pattern) + 1
        cols = max(c for _, c in pattern) + 1
        needed = max(rows, cols) + 4

        if needed > self.grid_size:
            new_size = min(80, needed)
            if new_size > self.grid_size:
                self.grid_size = new_size
                self.size_var.set(new_size)

        self.grid = [[0] * self.grid_size for _ in range(self.grid_size)]

        r_offset = (self.grid_size - rows) // 2
        c_offset = (self.grid_size - cols) // 2
        for r, c in pattern:
            rr, cc = r + r_offset, c + c_offset
            if 0 <= rr < self.grid_size and 0 <= cc < self.grid_size:
                self.grid[rr][cc] = 1

        self.generation = 0
        self.gen_label.config(text="Generation: 0")
        self._draw_grid()

    def randomize(self):
        if self.running:
            return
        self.grid = [
            [1 if random.random() < 0.25 else 0 for _ in range(self.grid_size)]
            for _ in range(self.grid_size)
        ]
        self.generation = 0
        self.gen_label.config(text="Generation: 0")
        self._draw_grid()


def main():
    root = tk.Tk()
    GameOfLife(root)
    root.mainloop()


if __name__ == "__main__":
    main()
