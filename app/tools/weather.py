import requests

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


class WeatherError(Exception):
    pass


def get_weather(city: str) -> dict:
    """
    Погода через Open-Meteo — бесплатный API без ключа.
    Сначала геокодинг (город -> координаты), потом текущая погода по координатам.
    """
    try:
        geo_resp = requests.get(
            GEOCODING_URL, params={"name": city, "count": 1, "language": "ru"}, timeout=10
        )
        geo_resp.raise_for_status()
    except requests.RequestException as e:
        raise WeatherError(f"Сервис погоды недоступен: {e}") from e

    results = geo_resp.json().get("results")
    if not results:
        raise WeatherError(f"Город не найден: {city}")
    loc = results[0]

    try:
        weather_resp = requests.get(
            FORECAST_URL,
            params={"latitude": loc["latitude"], "longitude": loc["longitude"], "current_weather": True},
            timeout=10,
        )
        weather_resp.raise_for_status()
    except requests.RequestException as e:
        raise WeatherError(f"Сервис погоды недоступен: {e}") from e

    current = weather_resp.json().get("current_weather", {})

    return {
        "city": loc.get("name", city),
        "country": loc.get("country", ""),
        "temperature_c": current.get("temperature"),
        "windspeed_kmh": current.get("windspeed"),
    }
