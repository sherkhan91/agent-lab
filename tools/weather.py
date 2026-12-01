def get_weather(city: str):
    """
    Get the current weather for a city.
    This is mock data 
    """
    weather_data = {
        "amsterdam": {
            "temperature": 12,
            "condition": "cloudy"
        },
        "london": {
            "temperature": 10,
            "condition": "rainy"
        },
        "karachi": {
            "temperature": 29,
            "condition": "sunny"
        }
    }

    city_key = city.lower()

    if city_key not in weather_data:
        return {
            "success": False,
            "message": f"No weather data for city {city}"
        }

    return {
        "success": True,
        "city": city,
        **weather_data[city_key]
    }