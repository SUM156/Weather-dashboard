"""
history.py  —  Saves every weather lookup to a CSV file for history tracking.

This lets the user see how weather has changed over time for cities
they've checked before.
"""

import csv
import os
from datetime import datetime
from typing import Dict, List

HISTORY_FILE = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "weather_history.csv"
)

CSV_HEADERS = ["timestamp", "city", "country", "temperature", "description", "humidity"]


def save_to_history(weather: Dict, filepath: str = HISTORY_FILE) -> None:
    """
    Append a weather lookup to the history CSV file.

    Args:
        weather : Parsed weather dict (from parser.parse_current_weather)
        filepath: Path to the CSV file.
    """
    file_exists = os.path.exists(filepath)

    with open(filepath, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)

        if not file_exists:
            writer.writerow(CSV_HEADERS)

        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            weather["city"],
            weather["country"],
            weather["temperature"],
            weather["description"],
            weather["humidity"],
        ])


def load_history(filepath: str = HISTORY_FILE) -> List[Dict]:
    """
    Load all past weather lookups from the history CSV file.

    Args:
        filepath: Path to the CSV file.

    Returns:
        List of dicts, one per historical lookup. Empty list if no
        history file exists yet.
    """
    if not os.path.exists(filepath):
        return []

    with open(filepath, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader)


def get_history_for_city(city: str, filepath: str = HISTORY_FILE) -> List[Dict]:
    """
    Get all historical lookups for a specific city.

    Args:
        city    : City name to filter by (case-insensitive).
        filepath: Path to the CSV file.

    Returns:
        List of matching history entries, most recent last.
    """
    all_history = load_history(filepath)
    return [h for h in all_history if h["city"].lower() == city.lower()]


def clear_history(filepath: str = HISTORY_FILE) -> bool:
    """
    Delete the history file completely.

    Args:
        filepath: Path to the CSV file.

    Returns:
        True if a file was deleted, False if no file existed.
    """
    if os.path.exists(filepath):
        os.remove(filepath)
        return True
    return False