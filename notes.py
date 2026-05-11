#!/usr/bin/env python3
"""notes.py - Store and query notes organized by subject."""

import argparse
import os
import sys
from datetime import datetime
from pathlib import Path

NOTES_DIR = Path(__file__).parent / "notes"


def subject_file(subject: str) -> Path:
    safe = subject.lower().replace(" ", "_")
    return NOTES_DIR / f"{safe}.md"


def add_note(subject: str, text: str) -> None:
    NOTES_DIR.mkdir(exist_ok=True)
    path = subject_file(subject)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    entry = f"- [{timestamp}] {text}\n"
    if not path.exists():
        path.write_text(f"# {subject.title()}\n\n")
    with path.open("a") as f:
        f.write(entry)
    print(f"Note added to '{subject}'.")


def list_subjects() -> None:
    if not NOTES_DIR.exists() or not any(NOTES_DIR.glob("*.md")):
        print("No subjects found.")
        return
    print("Subjects:")
    for p in sorted(NOTES_DIR.glob("*.md")):
        subject = p.stem.replace("_", " ").title()
        count = sum(1 for line in p.read_text().splitlines() if line.startswith("- ["))
        print(f"  {subject} ({count} note{'s' if count != 1 else ''})")


def list_notes(subject: str) -> None:
    path = subject_file(subject)
    if not path.exists():
        print(f"No notes found for subject '{subject}'.")
        return
    print(path.read_text(), end="")


def search_notes(query: str) -> None:
    if not NOTES_DIR.exists():
        print("No notes found.")
        return
    query_lower = query.lower()
    found = False
    for path in sorted(NOTES_DIR.glob("*.md")):
        matches = [
            line for line in path.read_text().splitlines()
            if line.startswith("- [") and query_lower in line.lower()
        ]
        if matches:
            subject = path.stem.replace("_", " ").title()
            print(f"[{subject}]")
            for m in matches:
                print(f"  {m}")
            found = True
    if not found:
        print(f"No notes matching '{query}'.")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Store and query notes by subject.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  notes.py add python 'List comprehensions are faster than map()'\n"
            "  notes.py list python\n"
            "  notes.py subjects\n"
            "  notes.py search 'comprehension'\n"
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="Add a note to a subject")
    p_add.add_argument("subject", help="Subject name")
    p_add.add_argument("text", help="Note text")

    p_list = sub.add_parser("list", help="List notes for a subject")
    p_list.add_argument("subject", help="Subject name")

    sub.add_parser("subjects", help="List all subjects")

    p_search = sub.add_parser("search", help="Search notes across all subjects")
    p_search.add_argument("query", help="Search query")

    args = parser.parse_args()

    if args.command == "add":
        add_note(args.subject, args.text)
    elif args.command == "list":
        list_notes(args.subject)
    elif args.command == "subjects":
        list_subjects()
    elif args.command == "search":
        search_notes(args.query)


if __name__ == "__main__":
    main()
