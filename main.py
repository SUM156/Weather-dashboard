"""
main.py  —  Weather Dashboard CLI
====================================================
Day 4 of 60 · Python Portfolio Project

HOW TO RUN:
    python main.py

SETUP REQUIRED:
    1. Get a FREE API key at: https://openweathermap.org/api
    2. Copy .env.example to .env
    3. Paste your key into .env

WHAT IT DOES:
    1. Show current weather for any city
    2. Show 5-day forecast
    3. Track search history in a local CSV file
"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from src.api_client import WeatherClient, WeatherAPIError
from src.parser import parse_current_weather, parse_forecast
from src.history import save_to_history, load_history, clear_history
from src.display import (
    print_banner, print_menu, print_current_weather, print_forecast,
    print_history, print_error, print_info, print_success
)

# ── Load .env file manually (no extra dependency needed) ───────────────
def load_env_file(filepath=".env"):
    """Read a simple .env file and load values into os.environ."""
    if not os.path.exists(filepath):
        return
    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            os.environ.setdefault(key.strip(), value.strip())


load_env_file()


def ask(prompt: str) -> str:
    """Ask user a question and return their answer."""
    try:
        return input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        return ""


def handle_current_weather(client: WeatherClient):
    """Menu option 1: Show current weather for a city."""
    city = ask("  🏙️  Enter city name: ")
    if not city:
        print_error("No city entered.")
        return

    units = ask("  Units — metric (°C) or imperial (°F)? [metric]: ").lower() or "metric"
    if units not in ("metric", "imperial"):
        units = "metric"

    try:
        print_info(f"Fetching weather for {city}...")
        raw = client.get_current_weather(city, units=units)
        weather = parse_current_weather(raw)
        print_current_weather(weather, units=units)

        save_to_history(weather)

    except WeatherAPIError as e:
        print_error(str(e))
    except KeyError as e:
        print_error(f"Unexpected response from weather service: {e}")


def handle_forecast(client: WeatherClient):
    """Menu option 2: Show 5-day forecast for a city."""
    city = ask("  🏙️  Enter city name: ")
    if not city:
        print_error("No city entered.")
        return

    units = ask("  Units — metric (°C) or imperial (°F)? [metric]: ").lower() or "metric"
    if units not in ("metric", "imperial"):
        units = "metric"

    try:
        print_info(f"Fetching forecast for {city}...")
        raw = client.get_forecast(city, units=units)
        forecast = parse_forecast(raw, days=5)
        print_forecast(forecast, city, units=units)

    except WeatherAPIError as e:
        print_error(str(e))
    except KeyError as e:
        print_error(f"Unexpected response from weather service: {e}")


def handle_history():
    """Menu option 3: View search history."""
    history = load_history()
    print_history(history)


def handle_clear_history():
    """Menu option 4: Clear all search history."""
    confirm = ask("  ⚠️  Delete all history? Type 'yes' to confirm: ").lower()
    if confirm == "yes":
        deleted = clear_history()
        if deleted:
            print_success("History cleared.")
        else:
            print_info("No history file existed.")
    else:
        print_info("Cancelled.")


def run():
    """Main interactive loop."""
    print_banner()

    client = WeatherClient()

    if not client.has_valid_key():
        print_error("No API key found!")
        print_info(
            "1. Get a FREE key at https://openweathermap.org/api\n"
            "     2. Copy .env.example to .env\n"
            "     3. Paste your key into the .env file\n"
            "     4. Restart this app"
        )
        print()

    handlers = {
        "1": lambda: handle_current_weather(client),
        "2": lambda: handle_forecast(client),
        "3": handle_history,
        "4": handle_clear_history,
    }

    while True:
        print_menu()
        choice = ask("  👉 Enter your choice: ")

        if choice == "0":
            print_success("Stay safe out there! Goodbye. 👋\n")
            break

        handler = handlers.get(choice)
        if handler:
            try:
                handler()
            except KeyboardInterrupt:
                print()
                print_info("Action cancelled.")
        else:
            print_error("Invalid choice. Please enter 0-4.")


if __name__ == "__main__":
    try:
        run()
    except KeyboardInterrupt:
        print("\n\n  👋 Goodbye!\n")
        sys.exit(0)