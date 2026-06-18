"""
display.py  —  Colored terminal output for the Weather Dashboard.
"""

from typing import Dict, List


class C:
    RESET  = "\033[0m"
    BOLD   = "\033[1m"
    RED    = "\033[91m"
    YELLOW = "\033[93m"
    GREEN  = "\033[92m"
    CYAN   = "\033[96m"
    GRAY   = "\033[90m"
    BLUE   = "\033[94m"


def _line(width=54):
    print(C.GRAY + "─" * width + C.RESET)


def print_banner():
    """Print the app welcome banner."""
    print(C.CYAN + C.BOLD + """
╔══════════════════════════════════════════════════╗
║         🌦️   Weather Dashboard CLI  🌦️           ║
║          Day 4 of 60 · Python Portfolio          ║
╚══════════════════════════════════════════════════╝
""" + C.RESET)


def print_menu():
    """Print the main menu."""
    print()
    print(C.CYAN + C.BOLD + "  📌 MAIN MENU" + C.RESET)
    _line()
    print(f"  {C.CYAN}[1]{C.RESET}  🌤️   Current Weather")
    print(f"  {C.CYAN}[2]{C.RESET}  📅  5-Day Forecast")
    print(f"  {C.CYAN}[3]{C.RESET}  📜  View Search History")
    print(f"  {C.CYAN}[4]{C.RESET}  🧹  Clear History")
    print(f"  {C.CYAN}[0]{C.RESET}  👋  Exit")
    _line()


def print_current_weather(weather: Dict, units: str = "metric"):
    """Display current weather in a clean formatted card."""
    unit_symbol = "°C" if units == "metric" else "°F"
    speed_unit  = "m/s" if units == "metric" else "mph"

    print()
    print(C.CYAN + C.BOLD + f"  {weather['icon_emoji']}  {weather['city']}, {weather['country']}" + C.RESET)
    _line()
    print(f"  {C.YELLOW}{C.BOLD}{weather['temperature']}{unit_symbol}{C.RESET}  "
          f"{C.GRAY}(feels like {weather['feels_like']}{unit_symbol}){C.RESET}")
    print(f"  {weather['description']}")
    print()
    print(f"  {C.GRAY}💧 Humidity   :{C.RESET} {weather['humidity']}%")
    print(f"  {C.GRAY}💨 Wind Speed :{C.RESET} {weather['wind_speed']} {speed_unit}")
    print(f"  {C.GRAY}🔽 Pressure   :{C.RESET} {weather['pressure']} hPa")
    print(f"  {C.GRAY}🌅 Sunrise    :{C.RESET} {weather['sunrise']}")
    print(f"  {C.GRAY}🌇 Sunset     :{C.RESET} {weather['sunset']}")
    _line()


def print_forecast(forecast: List[Dict], city: str, units: str = "metric"):
    """Display a 5-day forecast as a table."""
    unit_symbol = "°C" if units == "metric" else "°F"

    print()
    print(C.CYAN + C.BOLD + f"  📅  5-Day Forecast for {city}" + C.RESET)
    _line()

    if not forecast:
        print(f"  {C.GRAY}No forecast data available.{C.RESET}")
        _line()
        return

    for day in forecast:
        temp_str = f"{day['temp']}{unit_symbol}"
        print(f"  {day['icon_emoji']}  {C.BOLD}{day['date']:<12}{C.RESET}  "
              f"{C.YELLOW}{temp_str:<8}{C.RESET}  {day['description']}")

    _line()


def print_history(history: List[Dict]):
    """Display search history as a table."""
    print()
    print(C.CYAN + C.BOLD + "  📜  Search History" + C.RESET)
    _line()

    if not history:
        print(f"  {C.GRAY}No history yet. Search for weather to build history!{C.RESET}")
        _line()
        return

    # Show most recent first
    for entry in reversed(history[-15:]):  # last 15 entries
        print(f"  {C.GRAY}{entry['timestamp']}{C.RESET}  "
              f"{C.CYAN}{entry['city']}{C.RESET}, {entry['country']}  "
              f"{C.YELLOW}{entry['temperature']}°{C.RESET}  "
              f"{entry['description']}")

    _line()
    print(f"  {C.GRAY}Total searches: {len(history)}{C.RESET}")


def print_error(message: str):
    print(C.RED + C.BOLD + f"\n  ❌  {message}" + C.RESET)


def print_info(message: str):
    print(C.BLUE + f"\n  ℹ️   {message}" + C.RESET)


def print_success(message: str):
    print(C.GREEN + C.BOLD + f"\n  ✅  {message}" + C.RESET)
    