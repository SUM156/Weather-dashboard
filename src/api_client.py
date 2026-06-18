"""
api_client.py  —  Talks to the OpenWeatherMap API.

This is the ONLY file that knows about HTTP requests.
Everything else in the app works with clean Python dicts.

Get a FREE API key at: https://openweathermap.org/api
(Free tier: 1,000 calls/day — more than enough for this app)
"""

import os
import requests
from typing import Dict, Optional

BASE_URL_CURRENT  = "https://api.openweathermap.org/data/2.5/weather"
BASE_URL_FORECAST = "https://api.openweathermap.org/data/2.5/forecast"


class WeatherAPIError(Exception):
    """Raised when the weather API request fails for any reason."""
    pass


class WeatherClient:
    """
    Client for fetching weather data from OpenWeatherMap.

    Usage:
        client = WeatherClient(api_key="your_key_here")
        data = client.get_current_weather("Karachi")
    """

    def __init__(self, api_key: Optional[str] = None):
        """
        Args:
            api_key: OpenWeatherMap API key. If None, reads from
                     the OPENWEATHER_API_KEY environment variable.
        """
        self.api_key = api_key or os.environ.get("OPENWEATHER_API_KEY", "")

    def has_valid_key(self) -> bool:
        """Check if an API key has been configured at all."""
        return bool(self.api_key and self.api_key.strip())

    def get_current_weather(self, city: str, units: str = "metric") -> Dict:
        """
        Fetch current weather for a city.

        Args:
            city : City name, e.g. "Karachi" or "London,UK"
            units: "metric" (Celsius) or "imperial" (Fahrenheit)

        Returns:
            Dict with weather data (see parser.py for structure).

        Raises:
            WeatherAPIError: If the API key is missing, the city is not
                              found, or the network request fails.
        """
        if not self.has_valid_key():
            raise WeatherAPIError(
                "No API key configured. Set OPENWEATHER_API_KEY in your "
                ".env file, or get a free key at openweathermap.org/api"
            )

        params = {
            "q"    : city,
            "appid": self.api_key,
            "units": units,
        }

        try:
            response = requests.get(BASE_URL_CURRENT, params=params, timeout=10)
        except requests.exceptions.ConnectionError:
            raise WeatherAPIError("No internet connection. Please check your network.")
        except requests.exceptions.Timeout:
            raise WeatherAPIError("Request timed out. The weather server may be slow.")

        if response.status_code == 401:
            raise WeatherAPIError("Invalid API key. Double-check your OPENWEATHER_API_KEY.")
        if response.status_code == 404:
            raise WeatherAPIError(f"City '{city}' not found. Check the spelling.")
        if response.status_code != 200:
            raise WeatherAPIError(f"API request failed (status {response.status_code}).")

        return response.json()

    def get_forecast(self, city: str, units: str = "metric") -> Dict:
        """
        Fetch 5-day forecast (3-hour intervals) for a city.

        Args:
            city : City name.
            units: "metric" or "imperial".

        Returns:
            Raw forecast dict from the API.

        Raises:
            WeatherAPIError: Same conditions as get_current_weather().
        """
        if not self.has_valid_key():
            raise WeatherAPIError(
                "No API key configured. Set OPENWEATHER_API_KEY in your "
                ".env file, or get a free key at openweathermap.org/api"
            )

        params = {
            "q"    : city,
            "appid": self.api_key,
            "units": units,
        }

        try:
            response = requests.get(BASE_URL_FORECAST, params=params, timeout=10)
        except requests.exceptions.ConnectionError:
            raise WeatherAPIError("No internet connection. Please check your network.")
        except requests.exceptions.Timeout:
            raise WeatherAPIError("Request timed out. The weather server may be slow.")

        if response.status_code == 401:
            raise WeatherAPIError("Invalid API key. Double-check your OPENWEATHER_API_KEY.")
        if response.status_code == 404:
            raise WeatherAPIError(f"City '{city}' not found. Check the spelling.")
        if response.status_code != 200:
            raise WeatherAPIError(f"API request failed (status {response.status_code}).")

        return response.json()