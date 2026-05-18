"""
CodePath — syllabus_loader.py
-----------------------------
Loads the 31-module syllabus from syllabus.json
and provides helper functions to work with it.
"""

import json
import sys
from pathlib import Path


def _find_syllabus_file() -> Path:
    """
    Locate syllabus.json whether we're running from source or
    inside a PyInstaller one-file exe.
    """
    # When PyInstaller bundles the app, it extracts data files into a
    # temp folder and stores the path in sys._MEIPASS.
    if hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS) / "syllabus.json"
    return Path(__file__).parent / "syllabus.json"


SYLLABUS_FILE = _find_syllabus_file()


def load_syllabus() -> dict:
    """Load the full syllabus from JSON."""
    with open(SYLLABUS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def get_modules() -> list:
    """Return list of all modules."""
    return load_syllabus()["modules"]


def get_module(module_id: str) -> dict | None:
    """Get a single module by its id (e.g. 'M1')."""
    for module in get_modules():
        if module["id"] == module_id:
            return module
    return None


def get_all_topic_ids() -> list:
    """Return a flat list of every topic id (e.g. '1.1', '1.2', '31.20')."""
    ids = []
    for module in get_modules():
        for topic in module["topics"]:
            ids.append(topic["id"])
    return ids


def total_topic_count() -> int:
    """How many topics in the whole syllabus."""
    return len(get_all_topic_ids())


def module_topic_count(module_id: str) -> int:
    """How many topics in a specific module."""
    module = get_module(module_id)
    return len(module["topics"]) if module else 0


# Quick self-test
if __name__ == "__main__":
    print("Running syllabus loader self-test...")
    modules = get_modules()
    print(f"  Total modules: {len(modules)}")
    print(f"  Total topics:  {total_topic_count()}")
    print(f"\nFirst 3 modules:")
    for m in modules[:3]:
        print(f"  {m['id']}: {m['title']} ({len(m['topics'])} topics)")
    print(f"\nLast module:")
    last = modules[-1]
    print(f"  {last['id']}: {last['title']} ({len(last['topics'])} topics)")
    print("\n✅ Syllabus loader test passed.")
