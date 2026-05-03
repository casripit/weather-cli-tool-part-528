#!/usr/bin/env python3
"""
Weather CLI Tool
Uses Open-Meteo API (no API key needed) to get weather forecasts.
Takes city name as input and prints 3-day forecast.
"""

import requests
import sys
from datetime import datetime, timedelta
from typing import Dict, List, Optional

# Open-Meteo API (free, no API key required)
GEOCODING_API = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_API = "https://api.open-meteo.com/v1/forecast"

def get_coordinates(city: str) -> Optional[Dict]:
    """Get latitude and longitude for a city."""
    try:
        params = {
            'name': city,
            'count': 1,
            'language': 'en',
            'format': 'json'
        }
        
        response = requests.get(GEOCODING_API, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        if 'results' in data and len(data['results']) > 0:
            result = data['results'][0]
            return {
                'name': result.get('name', city),
                'country': result.get('country', ''),
                'latitude': result['latitude'],
                'longitude': result['longitude']
            }
        else:
            return None
            
    except requests.RequestException as e:
        print(f"Error getting location: {e}")
        return None

def get_weather_forecast(lat: float, lon: float, days: int = 3) -> Optional[Dict]:
    """Get weather forecast for given coordinates."""
    try:
        params = {
            'latitude': lat,
            'longitude': lon,
            'daily': [
                'temperature_2m_max',
                'temperature_2m_min',
                'precipitation_sum',
                'weathercode',
                'windspeed_10m_max',
                'winddirection_10m_dominant',
                'uv_index_max'
            ],
            'current_weather': True,
            'timezone': 'auto',
            'forecast_days': days
        }
        
        response = requests.get(WEATHER_API, params=params, timeout=10)
        response.raise_for_status()
        
        return response.json()
        
    except requests.RequestException as e:
        print(f"Error getting weather data: {e}")
        return None

def get_weather_description(code: int) -> str:
    """Convert weather code to description."""
    weather_codes = {
        0: "Clear sky",
        1: "Mainly clear",
        2: "Partly cloudy",
        3: "Overcast",
        45: "Fog",
        48: "Fog",
        51: "Light drizzle",
        53: "Moderate drizzle",
        55: "Dense drizzle",
        56: "Light freezing drizzle",
        57: "Dense freezing drizzle",
        61: "Slight rain",
        63: "Moderate rain",
        65: "Heavy rain",
        66: "Light freezing rain",
        67: "Heavy freezing rain",
        71: "Slight snow",
        73: "Moderate snow",
        75: "Heavy snow",
        77: "Snow grains",
        80: "Slight rain showers",
        81: "Moderate rain showers",
        82: "Violent rain showers",
        85: "Slight snow showers",
        86: "Heavy snow showers",
        95: "Thunderstorm",
        96: "Thunderstorm with slight hail",
        99: "Thunderstorm with heavy hail"
    }
    
    return weather_codes.get(code, "Unknown")

def get_wind_direction(degrees: float) -> str:
    """Convert wind direction in degrees to compass direction."""
    directions = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
                  "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]
    
    index = round(degrees / 22.5) % 16
    return directions[index]

def get_uv_index_level(uv_index: float) -> str:
    """Get UV index level description."""
    if uv_index < 3:
        return "Low"
    elif uv_index < 6:
        return "Moderate"
    elif uv_index < 8:
        return "High"
    elif uv_index < 11:
        return "Very High"
    else:
        return "Extreme"

def format_temperature(temp: float) -> str:
    """Format temperature with degree symbol."""
    return f"{temp:.1f}°C"

def display_current_weather(current: Dict, location: Dict) -> None:
    """Display current weather conditions."""
    print(f"\n{'='*50}")
    print(f"CURRENT WEATHER - {location['name']}, {location['country']}")
    print(f"{'='*50}")
    
    temp = current['temperature']
    wind_speed = current['windspeed']
    wind_dir = get_wind_direction(current['winddirection'])
    weather_code = current['weathercode']
    
    print(f"Temperature: {format_temperature(temp)}")
    print(f"Conditions: {get_weather_description(weather_code)}")
    print(f"Wind: {wind_speed} km/h {wind_dir}")
    
    # Add time
    if 'time' in current:
        time_str = current['time']
        print(f"Updated: {time_str}")

def display_forecast(forecast: Dict, location: Dict) -> None:
    """Display weather forecast."""
    print(f"\n{'='*50}")
    print(f"3-DAY FORECAST - {location['name']}, {location['country']}")
    print(f"{'='*50}")
    
    daily = forecast.get('daily', {})
    dates = daily.get('time', [])
    max_temps = daily.get('temperature_2m_max', [])
    min_temps = daily.get('temperature_2m_min', [])
    precipitation = daily.get('precipitation_sum', [])
    weather_codes = daily.get('weathercode', [])
    wind_speeds = daily.get('windspeed_10m_max', [])
    wind_dirs = daily.get('winddirection_10m_dominant', [])
    uv_indices = daily.get('uv_index_max', [])
    
    for i in range(min(len(dates), 3)):
        date_str = dates[i]
        date_obj = datetime.strptime(date_str, "%Y-%m-%d")
        
        # Get day name
        if i == 0:
            day_name = "Today"
        elif i == 1:
            day_name = "Tomorrow"
        else:
            day_name = date_obj.strftime("%A")
        
        print(f"\n{day_name} ({date_str})")
        print("-" * 30)
        
        if i < len(max_temps):
            max_temp = max_temps[i]
            min_temp = min_temps[i]
            print(f"High/Low: {format_temperature(max_temp)} / {format_temperature(min_temp)}")
        
        if i < len(weather_codes):
            weather_code = weather_codes[i]
            print(f"Conditions: {get_weather_description(weather_code)}")
        
        if i < len(precipitation):
            precip = precipitation[i]
            if precip > 0:
                print(f"Precipitation: {precip} mm")
            else:
                print("Precipitation: None")
        
        if i < len(wind_speeds) and i < len(wind_dirs):
            wind_speed = wind_speeds[i]
            wind_dir = get_wind_direction(wind_dirs[i])
            print(f"Wind: {wind_speed} km/h {wind_dir}")
        
        if i < len(uv_indices):
            uv_index = uv_indices[i]
            uv_level = get_uv_index_level(uv_index)
            print(f"UV Index: {uv_index} ({uv_level})")

def get_weather_for_city(city: str) -> None:
    """Get and display weather for a city."""
    print(f"Getting weather for {city}...")
    
    # Get coordinates
    location = get_coordinates(city)
    if not location:
        print(f"City '{city}' not found. Please check the spelling.")
        return
    
    print(f"Found: {location['name']}, {location['country']}")
    
    # Get weather data
    weather_data = get_weather_forecast(location['latitude'], location['longitude'])
    if not weather_data:
        print("Failed to get weather data.")
        return
    
    # Display current weather
    if 'current_weather' in weather_data:
        display_current_weather(weather_data['current_weather'], location)
    
    # Display forecast
    display_forecast(weather_data, location)

def interactive_mode() -> None:
    """Interactive weather lookup mode."""
    print("\n" + "="*50)
    print("WEATHER CLI TOOL")
    print("="*50)
    print("Enter city names to get weather forecasts.")
    print("Type 'quit' or 'exit' to leave.")
    print("-" * 50)
    
    while True:
        try:
            city = input("\nEnter city name: ").strip()
            
            if city.lower() in ['quit', 'exit', 'q']:
                print("Goodbye!")
                break
            
            if not city:
                print("Please enter a city name.")
                continue
            
            get_weather_for_city(city)
            
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"Error: {e}")

def main():
    """Main function."""
    if len(sys.argv) > 1:
        # Command line mode
        city = " ".join(sys.argv[1:])
        get_weather_for_city(city)
    else:
        # Interactive mode
        interactive_mode()

if __name__ == "__main__":
    main()
