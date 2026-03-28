#!/usr/bin/env python3
"""
todo.py — simple command-line to-do list

Usage:
  python3 todo.py              # view all tasks
  python3 todo.py add <task>   # add a task
  python3 todo.py done <#>     # delete task by number
"""

import json
import os
import sys

TASKS_FILE = os.path.join(os.path.dirname(__file__), "tasks.json")


def load_tasks():
    if os.path.exists(TASKS_FILE):
        with open(TASKS_FILE) as f:
            return json.load(f)
    return []


def save_tasks(tasks):
    with open(TASKS_FILE, "w") as f:
        json.dump(tasks, f)


def cmd_list(tasks, _args):
    if not tasks:
        print("No tasks. Add one with: todo.py add <task>")
        return
    for i, task in enumerate(tasks, 1):
        print(f"  {i}. {task}")


def cmd_add(tasks, args):
    if not args:
        print("Usage: todo.py add <task description>")
        sys.exit(1)
    task = " ".join(args)
    tasks.append(task)
    save_tasks(tasks)
    print(f'Added: "{task}"')


def cmd_done(tasks, args):
    if not args:
        print("Usage: todo.py done <task number>")
        sys.exit(1)
    try:
        num = int(args[0])
    except ValueError:
        print(f"Invalid number: {args[0]}")
        sys.exit(1)
    if not (1 <= num <= len(tasks)):
        print(f"No task #{num}. You have {len(tasks)} task(s).")
        sys.exit(1)
    removed = tasks.pop(num - 1)
    save_tasks(tasks)
    print(f'Done: "{removed}"')


COMMANDS = {
    "add": cmd_add,
    "done": cmd_done,
}

ALIASES = {
    "list": "list",
    "view": "list",
    "ls": "list",
    "delete": "done",
    "remove": "done",
    "rm": "done",
    "del": "done",
}


def main():
    args = sys.argv[1:]
    tasks = load_tasks()

    if not args:
        cmd_list(tasks, [])
        return

    cmd = args[0].lower()
    rest = args[1:]

    if cmd in ALIASES:
        if ALIASES[cmd] == "list":
            cmd_list(tasks, rest)
        else:
            COMMANDS[ALIASES[cmd]](tasks, rest)
    elif cmd in COMMANDS:
        COMMANDS[cmd](tasks, rest)
    else:
        print(f"Unknown command: {cmd}")
        print("Commands: add <task>  |  done <#>  |  (no args to view)")
        sys.exit(1)


if __name__ == "__main__":
    main()
