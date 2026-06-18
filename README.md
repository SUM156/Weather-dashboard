# 🌦️ Weather Dashboard CLI

![Python](https://img.shields.io/badge/Python-3.9%2B-blue?style=for-the-badge&logo=python)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)
![Day](https://img.shields.io/badge/Portfolio-Day%204%20of%2060-orange?style=for-the-badge)
![Tests](https://img.shields.io/badge/Tests-31%20Passing-brightgreen?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Complete-success?style=for-the-badge)

> A real-time weather dashboard for your terminal — current conditions,
> 5-day forecast, and automatic search history tracking.

---

## 🎯 Problem It Solves

Checking weather usually means opening a browser or app. This CLI tool
brings live weather data straight into the terminal — perfect for
developers, sysadmins, and anyone who lives in the command line.
It also keeps a history log so you can track how weather changes
in cities you check often.

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🌤️ **Current Weather** | Temperature, feels-like, humidity, wind, pressure |
| 📅 **5-Day Forecast** | Daily outlook with conditions and temperatures |
| 🌅 **Sunrise/Sunset** | Local sunrise and sunset times for any city |
| 📜 **Search History** | Every lookup saved to CSV automatically |
| 🌡️ **Unit Toggle** | Switch between Celsius and Fahrenheit |
| 🎨 **Emoji Icons** | Weather conditions shown with intuitive emojis |
| 🛡️ **Robust Errors** | Clear messages for bad city names, no internet, invalid keys |
| 🧪 **Fully Tested** | 31 tests using mocked API data — no internet needed to test |

---

## 🏗️ Architecture

```
User Input (city name)
        ↓
api_client.py    ← Calls OpenWeatherMap API, handles HTTP errors
        ↓
parser.py        ← Converts messy raw JSON into clean flat dicts
        ↓
history.py       ← Saves every lookup to weather_history.csv
        ↓
display.py       ← Colored terminal cards and tables
```

**Why mock the API in tests?** Real API calls in tests would be slow,
require internet, and could hit rate limits. Mocking lets tests run
instantly and reliably, anywhere — a standard practice in production code.

---

## 📁 Project Structure

```
weather-dashboard/
│
├── src/
│   ├── __init__.py
│   ├── api_client.py     # HTTP requests to OpenWeatherMap
│   ├── parser.py          # Raw JSON → clean dict conversion
│   ├── history.py         # CSV history tracking
│   └── display.py         # Colored terminal output
│
├── tests/
│   ├── __init__.py
│   └── test_weather.py    # 31 unit tests (mocked, no internet needed)
│
├── main.py                 # Application entry point
├── requirements.txt
├── .env.example            # API key template (copy to .env)
├── .gitignore
└── README.md
```

---

## ⚡ Quick Start

### 1. Get a Free API Key
Sign up at [openweathermap.org/api](https://openweathermap.org/api) —
free tier includes 1,000 calls/day, more than enough for this project.

### 2. Installation

```bash
git clone https://github.com/YOUR_USERNAME/weather-dashboard.git
cd weather-dashboard

python -m venv venv
source venv/bin/activate   # Mac/Linux
venv\Scripts\activate      # Windows

pip install -r requirements.txt
```

### 3. Configure Your API Key

```bash
cp .env.example .env
# Open .env and paste your real API key
```

### 4. Run

```bash
python main.py
```

---

## 🎮 Usage

```
╔══════════════════════════════════════════════════╗
║         🌦️   Weather Dashboard CLI  🌦️           ║
║          Day 4 of 60 · Python Portfolio          ║
╚══════════════════════════════════════════════════╝

  📌 MAIN MENU
  ──────────────────────────────────────────────
  [1]  🌤️   Current Weather
  [2]  📅  5-Day Forecast
  [3]  📜  View Search History
  [4]  🧹  Clear History
  [0]  👋  Exit
```

### Example: Current Weather

```
  ☀️  Karachi, PK
  ──────────────────────────────────────────────
  32.5°C  (feels like 36.1°C)
  Clear Sky

  💧 Humidity   : 60%
  💨 Wind Speed : 10.5 m/s
  🔽 Pressure   : 1011 hPa
  🌅 Sunrise    : 06:15
  🌇 Sunset     : 18:42
```

---

## 🧪 Running Tests

```bash
python -m pytest tests/ -v
```

Tests use **mocked API responses** — no internet or API key required:

```
test_weather.py::TestParseCurrentWeather::test_parses_temperature PASSED
test_weather.py::TestWeatherClient::test_invalid_key_raises_401_error PASSED
...
====== 31 passed in 0.3s ======
```

---

## 🛠️ Tech Stack

| Technology | Purpose |
|------------|---------|
| **Python 3.9+** | Core language |
| **requests** | HTTP calls to OpenWeatherMap API |
| **csv** | History storage and retrieval |
| **unittest.mock** | Testing without real API calls |
| **pytest** | 31 unit tests |
| **OpenWeatherMap API** | Live weather data source |

---

## 🔮 Future Improvements

- [ ] Multi-city comparison view (side by side)
- [ ] Weather alerts/notifications for extreme conditions
- [ ] Air quality index integration
- [ ] Historical weather charts (matplotlib)
- [ ] Geolocation-based "weather near me"
- [ ] Export history report as PDF

---

## 📊 Project Scores

| Metric | Score |
|--------|-------|
| Portfolio Value | 7/10 |
| Recruiter Interest | 8/10 |
| Learning Value | 8/10 |
| Code Quality | 9/10 |

---

## 📄 License

MIT License — free to use in your own portfolio!

---

## 🚀 Part of 60-Day Python AI Portfolio Challenge

**Day 4 of 60** — one real-world project every day.

> *"APIs are how modern software talks to the world. Learn them well."*
