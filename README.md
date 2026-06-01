*This project has been created as part of the 42 curriculum by musipit, mozay*

# A-Maze-ing

## Description

A-Maze-ing is a Python-based maze generator that creates valid random mazes from a configuration file. The application can generate both perfect and non-perfect mazes, save them using a hexadecimal wall representation, display them visually, and calculate the shortest path between the entrance and exit.

### Features

* Random maze generation
* Reproducible generation using a seed
* Perfect maze support
* Shortest path calculation
* Maze export to file
* Terminal visualization
* Reusable maze generation module

## Instructions

### Requirements

* Python 3.10+
* flake8
* mypy

### Installation

```bash
make install
```

### Run

```bash
make run
```


### Lint

```bash
make lint
```

## Configuration File Format

Example:

```ini
WIDTH=20
HEIGHT=15
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=True
SEED=42
```

### Configuration Keys

| Key         | Description             |
| ----------- | ----------------------- |
| WIDTH       | Maze width              |
| HEIGHT      | Maze height             |
| ENTRY       | Entry coordinates       |
| EXIT        | Exit coordinates        |
| OUTPUT_FILE | Output filename         |
| PERFECT     | Generate a perfect maze |
| SEED        | Random seed             |

## Maze Generation Algorithm

This project uses the Recursive Backtracker algorithm.

### Why this algorithm?

* Simple implementation
* Fast execution
* Produces high-quality mazes
* Naturally generates perfect mazes
* Easy to adapt for additional features

## Reusable Module

The maze generation logic is encapsulated inside the `MazeGenerator` class.

Example:

```python
from maze_generator import MazeGenerator

maze = MazeGenerator(
    width=20,
    height=15,
    seed=42,
    perfect=True
)

maze.generate()

grid = maze.grid
path = maze.shortest_path()
```

The module can later be packaged as a reusable Python package (`mazegen`).

## Output Format

Each cell is represented by a hexadecimal digit:

| Bit | Direction |
| --- | --------- |
| 0   | North     |
| 1   | East      |
| 2   | South     |
| 3   | West      |

Example:

```text
FA13
8C25
```

After the maze data:

```text
0,0
19,14
EESSSEENNWW
```

## Resources

### References

* https://mypy.readthedocs.io
* https://flake8.pycqa.org
* https://en.wikipedia.org/wiki/Maze_generation_algorithm

### AI Usage

AI tools were used for:

* Algorithm research

All generated content was reviewed and understood before integration.

## Team & Project Management

### Team Members                   """example"""
| Member  | Role                                |
| ------- | ----------------------------------- |
| musipit | README, testing, etc.               |

### Planning

1. Configuration parser
2. Maze generation
3. Pathfinding
4. Export format
5. Visualization
6. Packaging

### What Worked Well

* Modular architecture
* Reusable generator class
* Type-safe implementation

### Improvements

* Additional generation algorithms
* Animated visualization
* Graphical interface

### Tools Used

* flake8
* mypy
