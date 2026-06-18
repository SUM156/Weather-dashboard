"""
parser.py  —  Converts raw OpenWeatherMap JSON into clean, simple dicts.

The raw API response is deeply nested and messy. This file is the
ONLY place that knows that messy structure — everything else in the
app works with simple, flat dictionaries.
"""

from datetime import datetime
from typing import Dict, List


def parse_current_weather(raw: Dict) -> Dict:
    """
    Extract the important fields from a raw current-weather API response.

    Args:
        raw: The raw dict returned by WeatherClient.get_current_weather()

    Returns:
        Clean dict:
        {
          "city"        : "Karachi",
          "country"     : "PK",
          "temperature" : 31.5,
          "feels_like"  : 34.2,
          "description" : "clear sky",
          "icon_emoji"  : "☀️",
          "humidity"    : 65,
          "wind_speed"  : 12.3,
          "pressure"    : 1012,
          "sunrise"     : "06:15",
          "sunset"      : "18:42",
        }

    Raises:
        KeyError: If the raw data is missing expected fields.
    """
    try:
        weather_main = raw["weather"][0]
        main_data    = raw["main"]
        wind_data    = raw.get("wind", {})
        sys_data     = raw.get("sys", {})

        sunrise_ts = sys_data.get("sunrise")
        sunset_ts  = sys_data.get("sunset")

        return {
            "city"       : raw.get("name", "Unknown"),
            "country"    : sys_data.get("country", ""),
            "temperature": round(main_data["temp"], 1),
            "feels_like" : round(main_data["feels_like"], 1),
            "description": weather_main["description"].title(),
            "icon_emoji" : get_weather_emoji(weather_main["icon"]),
            "humidity"   : main_data["humidity"],
            "wind_speed" : wind_data.get("speed", 0),
            "pressure"   : main_data["pressure"],
            "sunrise"    : _format_time(sunrise_ts) if sunrise_ts else "N/A",
            "sunset"     : _format_time(sunset_ts) if sunset_ts else "N/A",
        }
    except (KeyError, IndexError) as e:
        raise KeyError(f"Unexpected API response format: missing {e}")


def parse_forecast(raw: Dict, days: int = 5) -> List[Dict]:
    """
    Extract a simplified daily forecast from raw 3-hour interval data.

    The OpenWeatherMap free forecast API returns data every 3 hours.
    This function picks ONE representative reading per day (around noon)
    to build a clean "5-day forecast" view.

    Args:
        raw : Raw dict returned by WeatherClient.get_forecast()
        days: Number of days to return (default 5).

    Returns:
        List of dicts, one per day:
        [
          {"date": "2026-06-15", "temp": 32.1, "description": "Clear Sky", "icon_emoji": "☀️"},
          ...
        ]
    """
    daily_data: Dict[str, Dict] = {}

    for entry in raw.get("list", []):
        dt_txt = entry["dt_txt"]              # e.g. "2026-06-15 12:00:00"
        date_str, time_str = dt_txt.split(" ")

        # Prefer the reading closest to noon for each day
        if date_str not in daily_data or time_str == "12:00:00":
            daily_data[date_str] = {
                "date"       : date_str,
                "temp"       : round(entry["main"]["temp"], 1),
                "description": entry["weather"][0]["description"].title(),
                "icon_emoji" : get_weather_emoji(entry["weather"][0]["icon"]),
                "humidity"   : entry["main"]["humidity"],
            }

    # Return sorted list, limited to requested number of days
    sorted_days = sorted(daily_data.values(), key=lambda x: x["date"])
    return sorted_days[:days]


def get_weather_emoji(icon_code: str) -> str:
    """
    Map OpenWeatherMap icon codes to emoji for terminal display.

    Args:
        icon_code: Code like "01d", "10n", etc.

    Returns:
        An emoji string representing the weather condition.
    """
    # First two characters identify weather type, last char is day/night
    code = icon_code[:2] if icon_code else "01"

    emoji_map = {
        "01": "☀️",   # clear sky
        "02": "🌤️",   # few clouds
        "03": "☁️",   # scattered clouds
        "04": "☁️",   # broken/overcast clouds
        "09": "🌧️",   # shower rain
        "10": "🌦️",   # rain
        "11": "⛈️",   # thunderstorm
        "13": "❄️",   # snow
        "50": "🌫️",   # mist/fog
    }
    return emoji_map.get(code, "🌡️")


def _format_time(unix_timestamp: int) -> str:
    """Convert a Unix timestamp to HH:MM format."""
    return datetime.fromtimestamp(unix_timestamp).strftime("%H:%M")
