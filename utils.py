"""
utils.py
Helper functions for ThermoSwift Pro: history persistence, statistics,
random facts, CSV export, and settings persistence.
"""

import json
import os
import csv
import random
from datetime import datetime
from collections import Counter

HISTORY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "history.json")
SETTINGS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "settings.json")

DEFAULT_SETTINGS = {
    "appearance_mode": "Dark",
    "font_size": 14,
    "decimal_precision": 2,
}

FACTS = [
    "Water freezes at 0°C (32°F) at standard atmospheric pressure.",
    "Water boils at 100°C (212°F) at sea level.",
    "Celsius and Fahrenheit scales intersect at exactly -40°.",
    "The surface of the Sun is roughly 5,500°C (9,932°F).",
    "Absolute zero, 0 Kelvin, is -273.15°C — the coldest possible temperature.",
    "The human body's average temperature is about 37°C (98.6°F).",
    "The coldest temperature ever recorded on Earth was -89.2°C in Antarctica.",
    "The hottest air temperature ever recorded was 56.7°C in Death Valley.",
    "Kelvin has no negative values — it starts at absolute zero.",
    "Dry ice (frozen CO2) sublimates at -78.5°C.",
]


# ---------------------------------------------------------------------------
# History management
# ---------------------------------------------------------------------------

def load_history():
    """Load conversion history from disk. Returns a list of entries."""
    if not os.path.exists(HISTORY_FILE):
        return []
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list):
                return data
            return []
    except (json.JSONDecodeError, OSError):
        return []


def save_history(entry: dict):
    """Append a single conversion entry to history.json and persist it."""
    history = load_history()
    history.insert(0, entry)
    # Keep history from growing unbounded
    history = history[:500]
    try:
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(history, f, indent=2)
    except OSError:
        pass
    return history


def clear_history():
    """Erase all stored conversion history."""
    try:
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump([], f)
    except OSError:
        pass
    return []


def export_history_csv(path: str):
    """Export the full history to a CSV file at `path`. Returns True/False."""
    history = load_history()
    try:
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Timestamp", "Input", "From Unit", "Output", "To Unit"])
            for entry in history:
                writer.writerow([
                    entry.get("timestamp", ""),
                    entry.get("input_value", ""),
                    entry.get("from_unit", ""),
                    entry.get("output_value", ""),
                    entry.get("to_unit", ""),
                ])
        return True
    except OSError:
        return False


# ---------------------------------------------------------------------------
# Statistics
# ---------------------------------------------------------------------------

def calculate_statistics(history=None):
    """
    Compute summary statistics from the conversion history.
    Returns a dict with total_conversions, most_used_scale, last_conversion_time.
    """
    if history is None:
        history = load_history()

    if not history:
        return {
            "total_conversions": 0,
            "most_used_scale": "—",
            "last_conversion_time": "—",
        }

    scale_counter = Counter()
    for entry in history:
        scale_counter[entry.get("from_unit", "")] += 1
        scale_counter[entry.get("to_unit", "")] += 1

    most_used = scale_counter.most_common(1)[0][0] if scale_counter else "—"
    last_time = history[0].get("timestamp", "—")

    return {
        "total_conversions": len(history),
        "most_used_scale": most_used,
        "last_conversion_time": last_time,
    }


# ---------------------------------------------------------------------------
# Facts
# ---------------------------------------------------------------------------

def show_random_fact():
    """Return a random temperature-related fact string."""
    return random.choice(FACTS)


# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------

def load_settings():
    """Load user settings, falling back to defaults."""
    if not os.path.exists(SETTINGS_FILE):
        return DEFAULT_SETTINGS.copy()
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            merged = DEFAULT_SETTINGS.copy()
            merged.update(data)
            return merged
    except (json.JSONDecodeError, OSError):
        return DEFAULT_SETTINGS.copy()


def save_settings(settings: dict):
    """Persist user settings to disk."""
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(settings, f, indent=2)
    except OSError:
        pass


def reset_settings():
    """Reset settings to defaults and clear history."""
    save_settings(DEFAULT_SETTINGS.copy())
    clear_history()
    return DEFAULT_SETTINGS.copy()


def now_string():
    """Human readable current timestamp."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
