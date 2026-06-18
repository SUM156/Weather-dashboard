"""
test_weather.py
================
Unit tests for Weather Dashboard CLI.

IMPORTANT: These tests use MOCK data (fake sample API responses).
They do NOT make real internet requests, so they run instantly
and don't need an API key.

Run with:
    python -m pytest tests/ -v

Covers:
  - parser.py  : parsing raw API JSON into clean dicts
  - history.py : saving/loading/clearing CSV history
  - api_client.py : error handling (with mocked requests)
"""

import os
import pytest
from unittest.mock import patch, MagicMock

from src.parser import parse_current_weather, parse_forecast, get_weather_emoji
from src.history import save_to_history, load_history, get_history_for_city, clear_history
from src.api_client import WeatherClient, WeatherAPIError


# ─────────────────────────────────────────────
# Sample Mock Data (fake API responses for testing)
# ─────────────────────────────────────────────

MOCK_CURRENT_WEATHER = {
    "name": "Karachi",
    "sys": {"country": "PK", "sunrise": 1718420000, "sunset": 1718468000},
    "main": {"temp": 32.5, "feels_like": 36.1, "humidity": 60, "pressure": 1011},
    "weather": [{"description": "clear sky", "icon": "01d"}],
    "wind": {"speed": 10.5},
}

MOCK_FORECAST = {
    "list": [
        {
            "dt_txt": "2026-06-15 12:00:00",
            "main": {"temp": 30.0, "humidity": 55},
            "weather": [{"description": "clear sky", "icon": "01d"}],
        },
        {
            "dt_txt": "2026-06-16 12:00:00",
            "main": {"temp": 31.5, "humidity": 58},
            "weather": [{"description": "few clouds", "icon": "02d"}],
        },
        {
            "dt_txt": "2026-06-17 12:00:00",
            "main": {"temp": 29.0, "humidity": 70},
            "weather": [{"description": "light rain", "icon": "10d"}],
        },
    ]
}


# ─────────────────────────────────────────────
# 1. Parser Tests
# ─────────────────────────────────────────────

class TestParseCurrentWeather:

    def test_parses_city_and_country(self):
        """Should correctly extract city name and country code."""
        result = parse_current_weather(MOCK_CURRENT_WEATHER)
        assert result["city"]    == "Karachi"
        assert result["country"] == "PK"

    def test_parses_temperature(self):
        """Should correctly extract and round temperature."""
        result = parse_current_weather(MOCK_CURRENT_WEATHER)
        assert result["temperature"] == 32.5
        assert result["feels_like"]  == 36.1

    def test_parses_description_titlecase(self):
        """Description should be converted to Title Case."""
        result = parse_current_weather(MOCK_CURRENT_WEATHER)
        assert result["description"] == "Clear Sky"

    def test_parses_humidity_and_pressure(self):
        """Should correctly extract humidity and pressure."""
        result = parse_current_weather(MOCK_CURRENT_WEATHER)
        assert result["humidity"] == 60
        assert result["pressure"] == 1011

    def test_parses_wind_speed(self):
        """Should correctly extract wind speed."""
        result = parse_current_weather(MOCK_CURRENT_WEATHER)
        assert result["wind_speed"] == 10.5

    def test_missing_wind_defaults_to_zero(self):
        """If wind data is missing, should default to 0."""
        data = dict(MOCK_CURRENT_WEATHER)
        data["wind"] = {}
        result = parse_current_weather(data)
        assert result["wind_speed"] == 0

    def test_includes_emoji(self):
        """Result should include an icon_emoji field."""
        result = parse_current_weather(MOCK_CURRENT_WEATHER)
        assert "icon_emoji" in result
        assert len(result["icon_emoji"]) > 0

    def test_malformed_data_raises_keyerror(self):
        """Missing required fields should raise KeyError."""
        bad_data = {"name": "Nowhere"}  # missing main, weather, etc.
        with pytest.raises(KeyError):
            parse_current_weather(bad_data)


class TestParseForecast:

    def test_returns_correct_number_of_days(self):
        """Should return one entry per unique date in the data."""
        result = parse_forecast(MOCK_FORECAST, days=5)
        assert len(result) == 3  # mock data has 3 unique dates

    def test_respects_days_limit(self):
        """Should not return more days than requested."""
        result = parse_forecast(MOCK_FORECAST, days=2)
        assert len(result) == 2

    def test_results_sorted_by_date(self):
        """Forecast days should be in chronological order."""
        result = parse_forecast(MOCK_FORECAST, days=5)
        dates = [day["date"] for day in result]
        assert dates == sorted(dates)

    def test_each_day_has_required_fields(self):
        """Each forecast day should have temp, description, icon."""
        result = parse_forecast(MOCK_FORECAST, days=5)
        for day in result:
            assert "date" in day
            assert "temp" in day
            assert "description" in day
            assert "icon_emoji" in day

    def test_empty_list_returns_empty(self):
        """Empty forecast data should return an empty list."""
        result = parse_forecast({"list": []}, days=5)
        assert result == []


class TestWeatherEmoji:

    def test_clear_sky_emoji(self):
        """Clear sky icon code should map to sun emoji."""
        assert get_weather_emoji("01d") == "☀️"

    def test_rain_emoji(self):
        """Rain icon code should map to rain emoji."""
        assert get_weather_emoji("10d") == "🌦️"

    def test_unknown_code_returns_default(self):
        """Unrecognized icon code should return a default emoji."""
        result = get_weather_emoji("99x")
        assert result == "🌡️"

    def test_day_and_night_same_emoji(self):
        """Day (d) and night (n) variants of same code should match."""
        assert get_weather_emoji("01d") == get_weather_emoji("01n")


# ─────────────────────────────────────────────
# 2. History Tests
# ─────────────────────────────────────────────

class TestHistory:

    def test_save_creates_file(self, tmp_path):
        """Saving history should create a CSV file."""
        filepath = str(tmp_path / "history.csv")
        weather = parse_current_weather(MOCK_CURRENT_WEATHER)
        save_to_history(weather, filepath=filepath)
        assert os.path.exists(filepath)

    def test_load_returns_saved_entry(self, tmp_path):
        """Loading history should return what was saved."""
        filepath = str(tmp_path / "history.csv")
        weather = parse_current_weather(MOCK_CURRENT_WEATHER)
        save_to_history(weather, filepath=filepath)

        history = load_history(filepath=filepath)
        assert len(history) == 1
        assert history[0]["city"] == "Karachi"

    def test_load_empty_when_no_file(self, tmp_path):
        """Loading history with no file should return empty list."""
        filepath = str(tmp_path / "nonexistent.csv")
        history = load_history(filepath=filepath)
        assert history == []

    def test_multiple_saves_accumulate(self, tmp_path):
        """Multiple saves should all appear in history."""
        filepath = str(tmp_path / "history.csv")
        weather = parse_current_weather(MOCK_CURRENT_WEATHER)
        save_to_history(weather, filepath=filepath)
        save_to_history(weather, filepath=filepath)
        save_to_history(weather, filepath=filepath)

        history = load_history(filepath=filepath)
        assert len(history) == 3

    def test_get_history_for_city_filters_correctly(self, tmp_path):
        """get_history_for_city should only return matching city entries."""
        filepath = str(tmp_path / "history.csv")
        karachi_weather = parse_current_weather(MOCK_CURRENT_WEATHER)
        save_to_history(karachi_weather, filepath=filepath)

        other_weather = dict(karachi_weather)
        other_weather["city"] = "London"
        save_to_history(other_weather, filepath=filepath)

        karachi_history = get_history_for_city("Karachi", filepath=filepath)
        assert len(karachi_history) == 1
        assert karachi_history[0]["city"] == "Karachi"

    def test_get_history_case_insensitive(self, tmp_path):
        """City filtering should be case-insensitive."""
        filepath = str(tmp_path / "history.csv")
        weather = parse_current_weather(MOCK_CURRENT_WEATHER)
        save_to_history(weather, filepath=filepath)

        result = get_history_for_city("KARACHI", filepath=filepath)
        assert len(result) == 1

    def test_clear_history_removes_file(self, tmp_path):
        """clear_history should delete the CSV file."""
        filepath = str(tmp_path / "history.csv")
        weather = parse_current_weather(MOCK_CURRENT_WEATHER)
        save_to_history(weather, filepath=filepath)
        assert os.path.exists(filepath)

        result = clear_history(filepath=filepath)
        assert result is True
        assert not os.path.exists(filepath)

    def test_clear_history_no_file_returns_false(self, tmp_path):
        """clear_history on nonexistent file should return False."""
        filepath = str(tmp_path / "nonexistent.csv")
        result = clear_history(filepath=filepath)
        assert result is False


# ─────────────────────────────────────────────
# 3. API Client Tests (using mocked requests)
# ─────────────────────────────────────────────

class TestWeatherClient:

    def test_no_api_key_raises_on_request(self):
        """Calling the API without a key should raise WeatherAPIError."""
        client = WeatherClient(api_key="")
        with pytest.raises(WeatherAPIError, match="No API key"):
            client.get_current_weather("Karachi")

    def test_has_valid_key_true(self):
        """has_valid_key() should return True when a key is set."""
        client = WeatherClient(api_key="some_fake_key_123")
        assert client.has_valid_key() is True

    def test_has_valid_key_false_when_empty(self):
        """has_valid_key() should return False when key is empty."""
        client = WeatherClient(api_key="")
        assert client.has_valid_key() is False

    @patch("src.api_client.requests.get")
    def test_successful_request_returns_json(self, mock_get):
        """A successful API call should return parsed JSON."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = MOCK_CURRENT_WEATHER
        mock_get.return_value = mock_response

        client = WeatherClient(api_key="fake_key")
        result = client.get_current_weather("Karachi")

        assert result["name"] == "Karachi"

    @patch("src.api_client.requests.get")
    def test_invalid_key_raises_401_error(self, mock_get):
        """A 401 response should raise an 'Invalid API key' error."""
        mock_response = MagicMock()
        mock_response.status_code = 401
        mock_get.return_value = mock_response

        client = WeatherClient(api_key="bad_key")
        with pytest.raises(WeatherAPIError, match="Invalid API key"):
            client.get_current_weather("Karachi")

    @patch("src.api_client.requests.get")
    def test_city_not_found_raises_404_error(self, mock_get):
        """A 404 response should raise a 'city not found' error."""
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_get.return_value = mock_response

        client = WeatherClient(api_key="fake_key")
        with pytest.raises(WeatherAPIError, match="not found"):
            client.get_current_weather("FakeCityXYZ")
            