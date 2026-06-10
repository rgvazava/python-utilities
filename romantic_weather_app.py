"""A romantic weather app for planning thoughtful moments with someone special.

Love Forecast is intentionally niche: it turns ordinary weather data into a
small, meaningful date plan for your girlfriend. It can fetch live weather from
Open-Meteo when you provide a location, or it can run a stable demo when you
want to preview the experience without using the network.
"""

import argparse
import json
import random
import textwrap
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Any

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
DEMO_TIME = "2026-02-14T18:30"

WEATHER_CODES = {
    0: "clear sky",
    1: "mostly clear",
    2: "partly cloudy",
    3: "cloudy",
    45: "misty",
    48: "frosty fog",
    51: "light drizzle",
    53: "drizzle",
    55: "steady drizzle",
    61: "light rain",
    63: "rain",
    65: "heavy rain",
    71: "light snow",
    73: "snow",
    75: "heavy snow",
    80: "passing showers",
    81: "showers",
    82: "heavy showers",
    95: "thunderstorms",
}

LOVE_NOTES = [
    "The sky is doing its thing, but you are still the brightest part of the day.",
    "Today deserves a pause, a deep breath, and a reminder that you are loved gently and completely.",
    "Whatever the weather decides, I choose you in every forecast.",
    "A small reminder: being beside you makes ordinary days feel handwritten.",
    "The world can be loud, but loving you feels like finding the quietest beautiful corner of it.",
]

MEMORY_PROMPTS = [
    "Take one photo of the sky and pair it with one sentence about a favorite memory together.",
    "Send her a two-line voice note: one thing you noticed about the day, and one thing you adore about her.",
    "Save tonight's weather as a tiny time capsule: temperature, song, snack, and one reason you are grateful for her.",
    "Write a 'weather receipt' for the day: what the clouds gave you, what her smile changed, and what you want to remember.",
]

DATE_IDEAS = {
    "clear": [
        "Sunset walk with a shared playlist and a promise to point out the prettiest color in the sky.",
        "Blanket stargazing date with hot tea, soft questions, and phones on silent.",
        "Golden-hour mini photo shoot where every picture is titled like a love poem.",
    ],
    "cloudy": [
        "Cozy cafe date: order two warm drinks and write each other secret notes on napkins.",
        "Window-seat reading hour with one shared dessert and a chapter read aloud.",
        "Cloud-shape walk: invent silly names for every cloud and keep the funniest one as an inside joke.",
    ],
    "rain": [
        "Rainy movie fort with fairy lights, her comfort snack, and a handwritten intermission note.",
        "Umbrella walk for two, ending with warm socks and a slow-dance song in the kitchen.",
        "Make a 'rain menu': soup, cocoa, candle, and three questions that make you feel closer.",
    ],
    "snow": [
        "Snow-globe evening: warm blankets, cinnamon drinks, and a tiny list of winter wishes together.",
        "Build a little snow heart outside, then come in for a favorite movie and warm hands.",
        "First-flake letter: write down one hope for your relationship and tuck it somewhere safe.",
    ],
    "storm": [
        "Stay-in safety date: candles, board game, and a playlist that makes the room feel softer.",
        "Thunderstorm gratitude jar: each rumble earns one note about something you love in her.",
        "Cook-together night with comfort food and a rule that every task gets one compliment.",
    ],
    "mist": [
        "Slow morning mystery walk with coffee and a made-up story about where the fog is going.",
        "Soft-focus photo date: capture tiny details, then choose one picture as the day's memory.",
        "Quiet porch moment with warm mugs and three dreams you have not said out loud yet.",
    ],
}

OUTFIT_HINTS = {
    "cold": "Bring a warm layer, hand-holding gloves, and something cozy enough for a long hug.",
    "mild": "Light layers are perfect; add one cute accessory that makes the date feel intentional.",
    "warm": "Keep it breezy, bring water, and choose a plan with shade or a sunset breeze.",
    "hot": "Make it gentle: breathable clothes, chilled drinks, and an indoor backup with air conditioning.",
}

SURPRISES = {
    "clear": "Hide a tiny flower or note where the sunlight will find it first.",
    "cloudy": "Bring a pen and leave a folded note inside her book, bag, or coat pocket.",
    "rain": "Pack warm socks or her favorite snack like you planned the whole storm around her comfort.",
    "snow": "Warm a mug before serving her drink so even the cup feels like a hug.",
    "storm": "Make a little power-outage basket: candle, snack, playlist, and one handwritten promise.",
    "mist": "Pick a quiet route and tell her one dream you want to build with her.",
}


@dataclass
class WeatherSnapshot:
    location: str
    temperature: float
    apparent_temperature: float
    precipitation_mm: float
    wind_speed: float
    weather_code: int
    fetched_at: str
    temperature_unit: str = "°C"
    wind_unit: str = "km/h"

    @property
    def description(self) -> str:
        return WEATHER_CODES.get(self.weather_code, "mysterious weather")


def unit_settings(unit_system: str) -> dict[str, str]:
    if unit_system == "imperial":
        return {
            "temperature_unit": "fahrenheit",
            "wind_speed_unit": "mph",
            "temperature_label": "°F",
            "wind_label": "mph",
        }

    return {
        "temperature_unit": "celsius",
        "wind_speed_unit": "kmh",
        "temperature_label": "°C",
        "wind_label": "km/h",
    }


def fetch_json(url: str, params: dict[str, Any]) -> dict[str, Any]:
    query = urllib.parse.urlencode(params)
    request = urllib.request.Request(
        f"{url}?{query}",
        headers={"User-Agent": "LoveForecast/1.0 (romantic-weather-app)"},
    )
    with urllib.request.urlopen(request, timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))


def geocode_location(location: str) -> tuple[str, float, float]:
    payload = fetch_json(
        GEOCODING_URL,
        {
            "name": location,
            "count": 1,
            "language": "en",
            "format": "json",
        },
    )
    results = payload.get("results", [])
    if not results:
        raise ValueError(f"I could not find weather coordinates for '{location}'.")

    match = results[0]
    place_parts = [match.get("name"), match.get("admin1"), match.get("country")]
    place_name = ", ".join(part for part in place_parts if part)
    return place_name, match["latitude"], match["longitude"]


def fetch_weather(location: str, unit_system: str) -> WeatherSnapshot:
    place_name, latitude, longitude = geocode_location(location)
    units = unit_settings(unit_system)
    payload = fetch_json(
        FORECAST_URL,
        {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m",
            "temperature_unit": units["temperature_unit"],
            "wind_speed_unit": units["wind_speed_unit"],
            "precipitation_unit": "mm",
            "timezone": "auto",
        },
    )
    current = payload["current"]
    return WeatherSnapshot(
        location=place_name,
        temperature=current["temperature_2m"],
        apparent_temperature=current["apparent_temperature"],
        precipitation_mm=current["precipitation"],
        wind_speed=current["wind_speed_10m"],
        weather_code=current["weather_code"],
        fetched_at=current["time"],
        temperature_unit=units["temperature_label"],
        wind_unit=units["wind_label"],
    )


def celsius_to_fahrenheit(celsius: float) -> float:
    return (celsius * 9 / 5) + 32


def demo_weather(location: str, unit_system: str) -> WeatherSnapshot:
    if unit_system == "imperial":
        temperature = celsius_to_fahrenheit(21.0)
        apparent_temperature = celsius_to_fahrenheit(20.5)
        wind_speed = 5.6
        temperature_unit = "°F"
        wind_unit = "mph"
    else:
        temperature = 21.0
        apparent_temperature = 20.5
        wind_speed = 9.0
        temperature_unit = "°C"
        wind_unit = "km/h"

    return WeatherSnapshot(
        location=location or "Somewhere only you two understand",
        temperature=temperature,
        apparent_temperature=apparent_temperature,
        precipitation_mm=0.0,
        wind_speed=wind_speed,
        weather_code=2,
        fetched_at=DEMO_TIME,
        temperature_unit=temperature_unit,
        wind_unit=wind_unit,
    )


def weather_mood(snapshot: WeatherSnapshot) -> str:
    description = snapshot.description
    if "thunder" in description:
        return "storm"
    if "rain" in description or "drizzle" in description or "showers" in description:
        return "rain"
    if "snow" in description or "frost" in description:
        return "snow"
    if "mist" in description or "fog" in description:
        return "mist"
    if "cloud" in description:
        return "cloudy"
    return "clear"


def apparent_celsius(snapshot: WeatherSnapshot) -> float:
    if snapshot.temperature_unit == "°F":
        return (snapshot.apparent_temperature - 32) * 5 / 9
    return snapshot.apparent_temperature


def wind_kph(snapshot: WeatherSnapshot) -> float:
    if snapshot.wind_unit == "mph":
        return snapshot.wind_speed * 1.60934
    return snapshot.wind_speed


def temperature_mood(snapshot: WeatherSnapshot) -> str:
    feels_like_celsius = apparent_celsius(snapshot)
    if feels_like_celsius < 8:
        return "cold"
    if feels_like_celsius < 22:
        return "mild"
    if feels_like_celsius < 30:
        return "warm"
    return "hot"


def comfort_score(snapshot: WeatherSnapshot) -> int:
    score = 100
    score -= min(abs(apparent_celsius(snapshot) - 21) * 2, 35)
    score -= min(snapshot.precipitation_mm * 12, 30)
    score -= min(wind_kph(snapshot) * 0.8, 25)
    return max(0, round(score))


def deterministic_choice(options: list[str], seed_text: str) -> str:
    rng = random.Random(seed_text)
    return rng.choice(options)


def wrap_line(label: str, value: str) -> str:
    return textwrap.fill(
        value,
        width=76,
        initial_indent=f"{label}: ",
        subsequent_indent=" " * (len(label) + 2),
    )


def build_forecast(snapshot: WeatherSnapshot, girlfriend_name: str) -> str:
    mood = weather_mood(snapshot)
    temp_mood = temperature_mood(snapshot)
    seed = f"{snapshot.location}-{snapshot.fetched_at}-{snapshot.weather_code}"
    date_idea = deterministic_choice(DATE_IDEAS[mood], seed)
    love_note = deterministic_choice(LOVE_NOTES, seed + "note")
    memory_prompt = deterministic_choice(MEMORY_PROMPTS, seed + "memory")
    surprise = SURPRISES[mood]
    score = comfort_score(snapshot)

    name = girlfriend_name.strip() or "my love"
    if not name.lower().startswith(("my ", "our ")):
        name = name.title()

    title = f"💌 Love Forecast for {name}"
    lines = [
        title,
        "═" * len(title),
        f"Location: {snapshot.location}",
        f"Weather: {snapshot.description.title()}",
        (
            "Temperature: "
            f"{snapshot.temperature:.1f}{snapshot.temperature_unit}, feels like "
            f"{snapshot.apparent_temperature:.1f}{snapshot.temperature_unit}"
        ),
        f"Rain right now: {snapshot.precipitation_mm:.1f} mm",
        f"Wind: {snapshot.wind_speed:.1f} {snapshot.wind_unit}",
        f"Cozy Compatibility: {score}/100",
        "",
        wrap_line("Today's romantic forecast", love_note),
        "",
        wrap_line("Date idea made for this weather", date_idea),
        "",
        wrap_line("Outfit whisper", OUTFIT_HINTS[temp_mood]),
        "",
        wrap_line("Pocket surprise", surprise),
        "",
        wrap_line("Meaningful little ritual", memory_prompt),
        "",
        "Tiny promise: No forecast is more important than making her feel chosen today.",
    ]
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create a romantic, meaningful weather forecast for your girlfriend."
    )
    parser.add_argument(
        "location",
        nargs="?",
        help="City or place name, such as 'Paris' or 'Austin'.",
    )
    parser.add_argument(
        "--name",
        default="my love",
        help="Her name or pet name to personalize the forecast.",
    )
    parser.add_argument(
        "--unit",
        choices=["metric", "imperial"],
        default="imperial",
        help="Display units. Defaults to imperial for US-friendly output.",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Show a stable sample forecast without calling the weather API.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.demo:
        snapshot = demo_weather(args.location or "Your favorite little corner of the world", args.unit)
    else:
        if not args.location:
            raise SystemExit("Please provide a location or run with --demo.")
        try:
            snapshot = fetch_weather(args.location, args.unit)
        except (OSError, urllib.error.URLError, ValueError, KeyError) as error:
            raise SystemExit(
                "I could not fetch live weather right now. "
                "Check the location or try the romantic preview with --demo. "
                f"Details: {error}"
            ) from error

    print(build_forecast(snapshot, args.name))


if __name__ == "__main__":
    main()
