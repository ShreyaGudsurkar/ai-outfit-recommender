import datetime
import os
import requests
from typing import Dict

class WeatherService:
    @staticmethod
    def fetch_weather_data(location: str) -> Dict:
        """Fetch current weather data for a given location using a free weather API."""
        api_key = os.getenv("OPENWEATHER_API_KEY", "")
        if not api_key:
            return WeatherService._get_mock_weather_data(location)

        url = f"https://api.openweathermap.org/data/2.5/weather?q={location}&units=metric&appid={api_key}"

        try:
            response = requests.get(url)
            if response.status_code == 200:
                data = response.json()
                return {
                    "temperature": data["main"]["temp"],
                    "temperature_feels_like": data["main"]["feels_like"],
                    "humidity": data["main"]["humidity"],
                    "description": data["weather"][0]["description"],
                    "wind_speed": data["wind"]["speed"],
                    "weather_condition": data["weather"][0]["main"].lower(),
                }
            else:
                print(f"Weather API call failed: {response.status_code} - {response.text}")
                return WeatherService._get_mock_weather_data(location)
        except Exception as e:
            print(f"Error fetching weather data: {str(e)}")
            return WeatherService._get_mock_weather_data(location)

    @staticmethod
    def _get_mock_weather_data(location: str) -> Dict:
        """Generate mock weather data when API access is not available."""
        current_month = datetime.datetime.now().month
        if current_month in [12, 1, 2]:  # Winter
            temp = round(float(5 + 10 * (0.5 - abs(0.5 - (datetime.datetime.now().day / 31)))), 1)
            condition = "cloudy" if datetime.datetime.now().day % 3 == 0 else "snowy" if datetime.datetime.now().day % 4 == 0 else "clear"
        elif current_month in [3, 4, 5]:  # Spring
            temp = round(float(15 + 10 * (0.5 - abs(0.5 - (datetime.datetime.now().day / 31)))), 1)
            condition = "rainy" if datetime.datetime.now().day % 3 == 0 else "partly cloudy" if datetime.datetime.now().day % 4 == 0 else "clear"
        elif current_month in [6, 7, 8]:  # Summer
            temp = round(float(25 + 10 * (0.5 - abs(0.5 - (datetime.datetime.now().day / 31)))), 1)
            condition = "thunderstorm" if datetime.datetime.now().day % 7 == 0 else "partly cloudy" if datetime.datetime.now().day % 3 == 0 else "clear"
        else:  # Fall
            temp = round(float(15 + 10 * (0.5 - abs(0.5 - (datetime.datetime.now().day / 31)))), 1)
            condition = "rainy" if datetime.datetime.now().day % 4 == 0 else "cloudy" if datetime.datetime.now().day % 3 == 0 else "clear"

        return {
            "temperature": temp,
            "temperature_feels_like": temp - 2 if condition in ["rainy", "cloudy", "snowy"] else temp,
            "humidity": 65 + (15 if condition in ["rainy", "snowy"] else 0),
            "description": condition,
            "wind_speed": 5 + (10 if condition in ["rainy", "thunderstorm"] else 0),
            "weather_condition": condition,
        }
