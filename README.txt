# Pathfinding Visualizer

A fully functional Search & Pathfinding Visualizer built using pure Python and its standard `tkinter` library. No additional package installations (like `pygame` or `numpy`) are required!

## Features
- **Breadth-First Search (BFS)**: Explores equally in all directions. Guarantees the shortest path.
- **Depth-First Search (DFS)**: Explores as far as possible along each branch before backtracking. Does not guarantee the shortest path.

## How to use
1. Run the `main.py` application:
   ```bash
   python3 main.py
   ```

2. **Interacting with the grid**:
   - **Left Click & Drag**: Draw black walls (barriers) on the grid.
   - **Right Click & Drag (or Two-Finger Click)**: Erase walls from the grid.
   - **Drag Start/End**: Left-click and hold the Start (Orange) or End (Blue) nodes to move them anywhere on the grid.

3. **Algorithms**:
   - Click any of the algorithm buttons at the top ("Run BFS", "Run DFS") to watch it solve the maze.
   - The green nodes show the "Open Set" (nodes being considered).
   - The blue nodes show the "Closed Set" (nodes already visited).
   - Once the goal is found, the **shortest path** will be drawn in yellow.

4. **Controls**:
   - **Clear Path**: Keep the walls, but clean the visited nodes and the path so you can run another algorithm.
   - **Reset Grid**: Clear everything and start with an empty board again.
   
Enjoy exploring how different search algorithms navigate constraints and mazes!
