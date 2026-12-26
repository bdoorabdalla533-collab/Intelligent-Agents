#!/usr/bin/env python3
import re

import openmeteo_requests
import requests

URL = "https://api.open-meteo.com/v1/forecast"
GEO_URL = "https://geocoding-api.open-meteo.com/v1/search"


def find_location(name):
    """Return (name, latitude, longitude), or None if not found."""
    response = requests.get(GEO_URL, params={"name": name, "count": 1},
                            timeout=10)
    response.raise_for_status()
    results = response.json().get("results")
    if not results:
        return None
    place = results[0]
    return place["name"], place["latitude"], place["longitude"]


WEATHER_WORDS = {
    "weather", "temperature", "temp", "humidity", "humid", "cloud", "clouds",
    "cloudy", "wind", "windy", "sky", "hot", "cold", "warm", "forecast",
}

# Words that are never part of the location name
OTHER_WORDS = {
    "a", "about", "an", "and", "are", "at", "be", "can", "could", "current",
    "currently", "degrees", "do", "does", "for", "get", "give", "hello", "hey",
    "hi", "how", "i", "in", "is", "it", "know", "like", "me", "much", "now",
    "of", "outside", "please", "right", "s", "show", "tell", "the", "there",
    "today", "tonight", "want", "what", "whats", "will", "would", "you",
}


def get_weather(latitude, longitude):
    params = {
        "latitude": latitude,
        "longitude": longitude,
        # The order here is the order of Variables(0), Variables(1), ...
        "current": ["temperature_2m", "relative_humidity_2m",
                    "cloud_cover", "wind_speed_10m"],
    }
    client = openmeteo_requests.Client()
    current = client.weather_api(URL, params=params)[0].Current()
    return [current.Variables(i).Value() for i in range(4)]


def extract_location(question):
    """Find the location name inside the question."""
    text = question.lower()
    # Prefer what comes after the last "in", "at" or "for"
    parts = re.split(r"\b(?:in|at|for)\b", text)
    for part in [parts[-1], text]:
        words = re.findall(r"[^\W\d_]+(?:[-'][^\W\d_]+)*", part)
        words = [w.removesuffix("'s") for w in words]
        words = [w for w in words
                 if w not in WEATHER_WORDS and w not in OTHER_WORDS]
        if words:
            return " ".join(words)
    return None


def describe_sky(cloud):
    if cloud < 10:
        return "there are no clouds in the sky"
    if cloud < 40:
        return "there are a few clouds in the sky"
    if cloud < 70:
        return "the sky is partly cloudy"
    return "there are a lot of clouds in the sky"


def answer(question):
    """Return the bot's reply to one question."""
    words = set(re.findall(r"[a-z]+", question.lower()))
    if not words & WEATHER_WORDS:
        return "Sorry, I can only answer questions about the weather."
    name = extract_location(question)
    if name is None:
        return "Please tell me the location, e.g. 'Weather in Paris?'"
    try:
        place = find_location(name)
        if place is None:
            return f"Sorry, I could not find the location '{name}'."
        city, latitude, longitude = place
        temperature, humidity, cloud, wind = get_weather(latitude, longitude)
    except Exception:
        return "Error: could not get the weather. Check your connection."
    return (f"The current weather in {city} is a temperature of "
            f"{temperature:.0f} degrees (C), a humidity of {humidity:.0f}%, "
            f"{describe_sky(cloud)} and a wind of {wind:.0f}km/h.")


def main():
    print("Ask me about the weather (type 'exit' to quit).")
    while True:
        question = input("Ask?: ").strip()
        if question.lower() in ("exit", "quit"):
            break
        if question:
            print(answer(question))


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nProgram stopped.")