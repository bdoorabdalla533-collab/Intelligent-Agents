#!/usr/bin/env python3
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


def main():
    name = input("Location?: ").strip()
    if not name:
        print("Error: location name cannot be empty.")
        return
    try:
        place = find_location(name)
        if place is None:
            print(f"Error: location '{name}' was not found.")
            return
        city, latitude, longitude = place
        temperature, humidity, cloud, wind = get_weather(latitude, longitude)
    except Exception:
        print("Error: could not get the weather. Check your connection.")
        return
    print(f"The current weather in {city} is:")
    print(f"- temperature(C): {temperature:.0f}")
    print(f"- humidity: {humidity:.0f}%")
    print(f"- cloud: {cloud:.0f}%")
    print(f"- wind: {wind:.0f}km/h")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nProgram stopped.")