#!/usr/bin/env python3
"""A-Maze-ing generator: read configuration, build a maze, and display it."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from mazegen import MazeData, MazeGenerator

Cell = Tuple[int, int]

MANDATORY_KEYS = {
    "WIDTH",
    "HEIGHT",
    "ENTRY",
    "EXIT",
    "OUTPUT_FILE",
    "PERFECT",
}

DEFAULT_CONFIG = "config.txt"

_THEME_NAMES = ["ascii", "unicode", "colour"]


def parse_bool(value: str) -> bool:
    normalized = value.strip().lower()
    if normalized in {"true", "yes", "1", "on"}:
        return True
    if normalized in {"false", "no", "0", "off"}:
        return False
    raise ValueError(f"Invalid boolean value: {value}")


def parse_coordinate(value: str) -> Cell:
    try:
        x_text, y_text = value.split(",")
        return int(y_text.strip()), int(x_text.strip())
    except ValueError as error:
        raise ValueError(f"Invalid coordinate '{value}'. Expected format x,y.") from error


def load_config(path: Path) -> Dict[str, str]:
    if not path.exists():
        raise FileNotFoundError(f"Configuration file not found: {path}")
    config: Dict[str, str] = {}
    with path.open(encoding="utf-8") as stream:
        for line_number, raw_line in enumerate(stream, start=1):
            line = raw_line.split("#", 1)[0].strip()
            if not line:
                continue
            if "=" not in line:
                raise ValueError(
                    f"Line {line_number}: invalid configuration format. "
                    f"Expected KEY=VALUE."
                )
            key, value = line.split("=", 1)
            config[key.strip().upper()] = value.strip()
    missing = MANDATORY_KEYS - set(config)
    if missing:
        raise ValueError(f"Missing mandatory configuration key(s): {', '.join(sorted(missing))}")
    return config


def build_maze(config: Dict[str, str]) -> MazeData:
    width = int(config["WIDTH"])
    height = int(config["HEIGHT"])
    entry = parse_coordinate(config["ENTRY"])
    exit_cell = parse_coordinate(config["EXIT"])
    output_file = config["OUTPUT_FILE"]
    perfect = parse_bool(config["PERFECT"])
    seed = int(config["SEED"]) if "SEED" in config and config["SEED"] else None

    generator = MazeGenerator(
        width=width,
        height=height,
        entry=entry,
        exit=exit_cell,
        perfect=perfect,
        seed=seed,
        include_pattern=True,
    )
    maze = generator.generate()
    if not maze.pattern_cells and width >= 7 and height >= 5:
        print(
            "Warning: the 42 pattern could not be placed without colliding "
            "with ENTRY or EXIT. The maze is still valid, but the pattern is omitted."
        )
    if not maze.pattern_cells and (width < 8 or height < 6):
        print(
            "Warning: maze is too small for a visible 42 pattern. "
            "The maze will be produced without it."
        )
    try:
        write_output_file(output_file, maze)
    except OSError as error:
        raise ValueError(f"Unable to write output file '{output_file}': {error}") from error
    return maze


def write_output_file(path: str, maze: MazeData) -> None:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8", newline="\n") as stream:
        for line in maze.hex_lines():
            stream.write(line + "\n")
        stream.write("\n")
        for line in maze.footer_lines():
            stream.write(line + "\n")


def print_summary(maze: MazeData, output_file: str) -> None:
    print("Maze generated successfully.")
    print(f"Size           : {maze.width} x {maze.height}")
    print(f"Entry          : ({maze.entry[1]}, {maze.entry[0]})")
    print(f"Exit           : ({maze.exit[1]}, {maze.exit[0]})")
    print(f"Output file    : {Path(output_file).name}")
    print(f"Perfect mode   : {maze.perfect}")
    print(f"Seed           : {maze.seed}")
    print(f"Shortest path  : {len(maze.path) - 1} steps")
    print(f"Path encoded   : {maze.shortest_path_directions()}")
    if maze.pattern_cells:
        print("42 pattern     : placed")
    else:
        print("42 pattern     : skipped")


def prompt_loop(config_path: Path, maze: MazeData) -> None:
    theme_index = 0
    show_path = True
    current = maze
    while True:
        print("\n" + current.render_ascii(show_path=show_path, theme=_THEME_NAMES[theme_index]))
        print("Commands: [R]egenerate  [P]ath toggle  [T]heme  [Q]uit")
        command = input("Command> ").strip().lower()
        if command in {"q", "quit"}:
            break
        if command in {"p", "path"}:
            show_path = not show_path
            continue
        if command in {"t", "theme"}:
            theme_index = (theme_index + 1) % len(_THEME_NAMES)
            continue
        if command in {"r", "regen", "regenerate"}:
            config = load_config(config_path)
            current = build_maze(config)
            continue
        print("Unknown command. Use R, P, T or Q.")


def parse_args(argv: List[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate an A-Maze-ing maze from a configuration file."
    )
    parser.add_argument(
        "config",
        nargs="?",
        default=DEFAULT_CONFIG,
        help="path to the config file (default: config.txt)",
    )
    return parser.parse_args(argv)


def main(argv: List[str]) -> int:
    args = parse_args(argv)
    try:
        config = load_config(Path(args.config))
        maze = build_maze(config)
        print_summary(maze, config["OUTPUT_FILE"])
        prompt_loop(Path(args.config), maze)
        return 0
    except FileNotFoundError as error:
        print(f"Error: {error}")
        return 1
    except ValueError as error:
        print(f"Error: {error}")
        return 1
    except KeyboardInterrupt:
        print("\nInterrupted.")
        return 130


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
