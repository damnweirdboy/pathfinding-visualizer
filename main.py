import tkinter as tk
from tkinter import ttk, messagebox
import queue
import time

ROWS = 40
COLS = 50
WIDTH = 15 # Size of a single node

class Node:
    def __init__(self, row, col, width):
        self.row = row
        self.col = col
        self.x = col * width
        self.y = row * width
        self.color = "white"
        self.neighbors = []
        self.width = width
        self.rect_id = None

    def get_pos(self):
        return self.row, self.col

    def is_closed(self):
        return self.color == "light blue"

    def is_open(self):
        return self.color == "light green"

    def is_barrier(self):
        return self.color == "black"

    def is_start(self):
        return self.color == "orange"

    def is_end(self):
        return self.color == "blue"

    def reset(self):
        self.color = "white"

    def make_start(self):
        self.color = "orange"

    def make_closed(self):
        self.color = "#add8e6" # light blue

    def make_open(self):
        self.color = "#90ee90" # light green

    def make_barrier(self):
        self.color = "black"

    def make_end(self):
        self.color = "#4169e1" # royal blue

    def make_path(self):
        self.color = "gold"

    def draw(self, canvas, create=False):
        if create:
            self.rect_id = canvas.create_rectangle(self.x, self.y, self.x + self.width, self.y + self.width, fill=self.color, outline="#dddddd")
        else:
            canvas.itemconfig(self.rect_id, fill=self.color)

    def update_neighbors(self, grid):
        self.neighbors = []
        # DOWN
        if self.row < ROWS - 1 and not grid[self.row + 1][self.col].is_barrier():
            self.neighbors.append(grid[self.row + 1][self.col])
        # UP
        if self.row > 0 and not grid[self.row - 1][self.col].is_barrier():
            self.neighbors.append(grid[self.row - 1][self.col])
        # RIGHT
        if self.col < COLS - 1 and not grid[self.row][self.col + 1].is_barrier():
            self.neighbors.append(grid[self.row][self.col + 1])
        # LEFT
        if self.col > 0 and not grid[self.row][self.col - 1].is_barrier():
            self.neighbors.append(grid[self.row][self.col - 1])

class PathfindingVisualizer:
    def __init__(self, root):
        self.root = root
        self.root.title("Python Pathfinding Visualizer (BFS, DFS)")
        
        self.start_node = None
        self.end_node = None
        self.grid = []
        self.dragging_mode = None # "barrier", "empty", "start", "end"
        self.running = False
        
        self.setup_ui()
        self.make_grid()
        self.draw_initial_grid()

    def setup_ui(self):
        # Tools frame
        frame = ttk.Frame(self.root)
        frame.pack(side=tk.TOP, fill=tk.X, padx=10, pady=10)

        instructions = "Left-Click / Drag to draw walls. Right-Click / Drag to erase.\nClick & hold Start/End nodes to drag them."
        ttk.Label(frame, text=instructions, font=('Arial', 11)).pack(side=tk.TOP, anchor=tk.W, pady=5)

        buttons_frame = ttk.Frame(frame)
        buttons_frame.pack(side=tk.TOP, fill=tk.X, pady=5)

        self.btn_bfs = ttk.Button(buttons_frame, text="Run BFS", command=lambda: self.run_algorithm("BFS"))
        self.btn_bfs.pack(side=tk.LEFT, padx=2)
        
        self.btn_dfs = ttk.Button(buttons_frame, text="Run DFS", command=lambda: self.run_algorithm("DFS"))
        self.btn_dfs.pack(side=tk.LEFT, padx=2)
        
        ttk.Button(buttons_frame, text="Clear Path", command=self.clear_path).pack(side=tk.LEFT, padx=20)
        ttk.Button(buttons_frame, text="Reset Grid", command=self.clear_grid).pack(side=tk.LEFT, padx=2)

        # Canvas
        self.canvas = tk.Canvas(self.root, width=COLS*WIDTH, height=ROWS*WIDTH, bg="white", highlightthickness=1, highlightbackground="grey")
        self.canvas.pack(side=tk.TOP, padx=10, pady=10)

        # Bindings
        self.canvas.bind("<Button-1>", self.on_left_click)
        self.canvas.bind("<B1-Motion>", self.on_left_drag)
        self.canvas.bind("<Button-2>", self.on_right_click) # Mac Trackpad Right-click
        self.canvas.bind("<B2-Motion>", self.on_right_drag)
        self.canvas.bind("<Button-3>", self.on_right_click) # Windows/Mouse Right-click
        self.canvas.bind("<B3-Motion>", self.on_right_drag)

    def make_grid(self):
        self.grid = []
        for i in range(ROWS):
            self.grid.append([])
            for j in range(COLS):
                node = Node(i, j, WIDTH)
                self.grid[i].append(node)

    def draw_initial_grid(self):
        for row in self.grid:
            for node in row:
                node.draw(self.canvas, create=True)
        # Place default start and end
        self.start_node = self.grid[ROWS//2][COLS//4]
        self.start_node.make_start()
        self.start_node.draw(self.canvas)
        
        self.end_node = self.grid[ROWS//2][3*COLS//4]
        self.end_node.make_end()
        self.end_node.draw(self.canvas)

    def get_clicked_pos(self, x, y):
        row = y // WIDTH
        col = x // WIDTH
        return row, col

    def on_left_click(self, event):
        if self.running: return
        row, col = self.get_clicked_pos(event.x, event.y)
        if row < 0 or row >= ROWS or col < 0 or col >= COLS: return
        
        node = self.grid[row][col]

        if not self.start_node and node != self.end_node:
            self.start_node = node
            self.start_node.make_start()
            self.start_node.draw(self.canvas)
            self.dragging_mode = "start"
        elif not self.end_node and node != self.start_node:
            self.end_node = node
            self.end_node.make_end()
            self.end_node.draw(self.canvas)
            self.dragging_mode = "end"
        elif node == self.start_node:
            self.dragging_mode = "start"
        elif node == self.end_node:
            self.dragging_mode = "end"
        else:
            self.dragging_mode = "barrier"
            if node != self.end_node and node != self.start_node:
                node.make_barrier()
                node.draw(self.canvas)

    def on_left_drag(self, event):
        if self.running: return
        row, col = self.get_clicked_pos(event.x, event.y)
        if row < 0 or row >= ROWS or col < 0 or col >= COLS: return
        
        node = self.grid[row][col]

        if self.dragging_mode == "barrier" and node != self.end_node and node != self.start_node:
            node.make_barrier()
            node.draw(self.canvas)
        elif self.dragging_mode == "start" and node != self.end_node and not node.is_barrier():
            self.start_node.reset()
            self.start_node.draw(self.canvas)
            self.start_node = node
            self.start_node.make_start()
            self.start_node.draw(self.canvas)
        elif self.dragging_mode == "end" and node != self.start_node and not node.is_barrier():
            self.end_node.reset()
            self.end_node.draw(self.canvas)
            self.end_node = node
            self.end_node.make_end()
            self.end_node.draw(self.canvas)

    def on_right_click(self, event):
        if self.running: return
        self.dragging_mode = "empty"
        self.on_right_drag(event)

    def on_right_drag(self, event):
        if self.running: return
        row, col = self.get_clicked_pos(event.x, event.y)
        if row < 0 or row >= ROWS or col < 0 or col >= COLS: return
        
        node = self.grid[row][col]
        # Allow erasing everything except start or end nodes
        if node == self.start_node:
            pass # Keep start
        elif node == self.end_node:
            pass # Keep end
        else:
            node.reset()
            node.draw(self.canvas)

    def update_canvas(self):
        self.root.update_idletasks()
        self.root.update()

    def clear_path(self):
        if self.running: return
        for row in self.grid:
            for node in row:
                if not node.is_barrier() and not node.is_start() and not node.is_end():
                    node.reset()
                    node.draw(self.canvas)

    def clear_grid(self):
        if self.running: return
        for row in self.grid:
            for node in row:
                if not node.is_start() and not node.is_end():
                    node.reset()
                    node.draw(self.canvas)

    def set_buttons_state(self, state):
        self.btn_bfs.config(state=state)
        self.btn_dfs.config(state=state)

    def reconstruct_path(self, came_from, current):
        while current in came_from:
            current = came_from[current]
            if current != self.start_node:
                current.make_path()
                current.draw(self.canvas)
                self.update_canvas()
                time.sleep(0.01)

    def run_algorithm(self, algorithm):
        if not self.start_node or not self.end_node:
            messagebox.showwarning("Error", "Need both start and end nodes!")
            return
        
        if self.running: return

        self.set_buttons_state(tk.DISABLED)
        self.clear_path()
        for row in self.grid:
            for node in row:
                node.update_neighbors(self.grid)

        self.running = True

        if algorithm == "BFS":
            self.bfs()
        elif algorithm == "DFS":
            self.dfs()

        self.running = False
        self.set_buttons_state(tk.NORMAL)
        
        # Redraw Start and End
        self.start_node.make_start()
        self.start_node.draw(self.canvas)
        self.end_node.make_end()
        self.end_node.draw(self.canvas)

    def bfs(self):
        start = self.start_node
        end = self.end_node
        q = queue.Queue()
        q.put(start)
        came_from = {}
        visited = {start}

        while not q.empty():
            current = q.get()

            if current == end:
                self.reconstruct_path(came_from, end)
                return True

            for neighbor in current.neighbors:
                if neighbor not in visited:
                    visited.add(neighbor)
                    came_from[neighbor] = current
                    if neighbor != end:
                        neighbor.make_open()
                        neighbor.draw(self.canvas)
                    q.put(neighbor)
            
            self.update_canvas()
            if current != start:
                current.make_closed()
                current.draw(self.canvas)
        
        messagebox.showinfo("Result", "No path found!")
        return False

    def dfs(self):
        start = self.start_node
        end = self.end_node
        stack = [start]
        came_from = {}
        visited = {start}

        while stack:
            current = stack.pop()

            if current == end:
                self.reconstruct_path(came_from, end)
                return True

            if current != start:
                current.make_closed()
                current.draw(self.canvas)
                self.update_canvas()
                time.sleep(0.005)

            for neighbor in current.neighbors:
                if neighbor not in visited:
                    visited.add(neighbor)
                    came_from[neighbor] = current
                    if neighbor != end:
                        neighbor.make_open()
                        neighbor.draw(self.canvas)
                    stack.append(neighbor)
                    
            self.update_canvas()

        messagebox.showinfo("Result", "No path found!")
        return False

if __name__ == "__main__":
    root = tk.Tk()
    root.resizable(False, False)
    app = PathfindingVisualizer(root)
    root.mainloop()
