#!/usr/bin/env python3
import openmeteo_requests

URL = "https://api.open-meteo.com/v1/forecast"


def ask_number(prompt, limit):
    """Ask for a number between -limit and +limit."""
    text = input(prompt).strip()
    try:
        value = float(text)
    except ValueError:
        raise ValueError(f"'{text}' is not a valid number.")
    if not -limit <= value <= limit:
        raise ValueError(f"Value must be between -{limit} and {limit}.")
    return value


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
    try:
        latitude = ask_number("Latitude?: ", 90)
        longitude = ask_number("Longitude?: ", 180)
    except ValueError as error:
        print(f"Error: {error}")
        return
    try:
        temperature, humidity, cloud, wind = get_weather(latitude, longitude)
    except Exception:
        print("Error: could not get the weather. Check your connection.")
        return
    print("The current weather for this location is:")
    print(f"- temperature(C): {temperature:.0f}")
    print(f"- humidity: {humidity:.0f}%")
    print(f"- cloud: {cloud:.0f}%")
    print(f"- wind: {wind:.0f}km/h")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nProgram stopped.")