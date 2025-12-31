import json
import os
import pandas as pd
import openmeteo_requests
import requests_cache
from retry_requests import retry
from langchain.tools import tool
from datetime import datetime

# Path to the data directory
DATA_DIR = os.path.join(os.path.dirname(__file__), "json_data")

# Setup the Open-Meteo API client with cache and retry on error
cache_session = requests_cache.CachedSession('.cache', expire_after=3600)
retry_session = retry(cache_session, retries=5, backoff_factor=0.2)
openmeteo = openmeteo_requests.Client(session=retry_session)

@tool
def flight_search(source: str, destination: str):
    """
    Searches for flights between source and destination cities from the flights.json database.
    Returns a list of available flights with details like airline, time, and price.
    """
    flights_path = os.path.join(DATA_DIR, "flights.json")
    with open(flights_path, 'r') as f:
        flights = json.load(f)
    
    # Simple filtering
    results = [f for f in flights if f['from'].lower() == source.lower() and f['to'].lower() == destination.lower()]
    
    if not results:
        return f"No flights found from {source} to {destination}."
    
    # Sort by price (cheapest first)
    results = sorted(results, key=lambda x: x['price'])
    return results

@tool
def hotel_recommendation(city: str, min_stars: int = 3, max_price: int = 10000):
    """
    Recommends hotels in a given city based on minimum stars and maximum price per night.
    Reads from hotels.json database.
    """
    hotels_path = os.path.join(DATA_DIR, "hotels.json")
    with open(hotels_path, 'r') as f:
        hotels = json.load(f)
    
    results = [h for h in hotels if h['city'].lower() == city.lower() 
               and h['stars'] >= min_stars 
               and h['price_per_night'] <= max_price]
    
    if not results:
        return f"No hotels found in {city} matching those criteria."
    
    # Sort by stars (highest first) then price (lowest first)
    results = sorted(results, key=lambda x: (-x['stars'], x['price_per_night']))
    return results[:5] # Return top 5

@tool
def place_discovery(city: str, place_type: str = None):
    """
    Discovers popular places/POIs in a given city. 
    Can be filtered by type (e.g., museum, park, beach, temple, lake, fort, market, monument).
    Reads from places.json database.
    """
    places_path = os.path.join(DATA_DIR, "places.json")
    with open(places_path, 'r') as f:
        places = json.load(f)
    
    results = [p for p in places if p['city'].lower() == city.lower()]
    
    if place_type:
        results = [p for p in results if p['type'].lower() == place_type.lower()]
    
    if not results:
        msg = f"No places found in {city}"
        if place_type: msg += f" of type {place_type}"
        return msg
    
    # Sort by rating (highest first)
    results = sorted(results, key=lambda x: x['rating'], reverse=True)
    return results[:5] # Return top 5

@tool
def weather_forecast(latitude: float, longitude: float, start_date: str, end_date: str):
    """
    Provides weather forecast for specific coordinates and date range.
    Dates should be in YYYY-MM-DD format.
    Uses Open-Meteo API.
    """
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": ["temperature_2m", "precipitation"],
        "start_date": start_date,
        "end_date": end_date,
        "timezone": "auto"
    }
    
    try:
        responses = openmeteo.weather_api(url, params=params)
        response = responses[0]
        
        hourly = response.Hourly()
        times = pd.date_range(
            start=pd.to_datetime(hourly.Time(), unit="s", utc=True),
            end=pd.to_datetime(hourly.TimeEnd(), unit="s", utc=True),
            freq=pd.Timedelta(seconds=hourly.Interval()),
            inclusive="left"
        )
        
        # Convert to a readable format
        data = {
            "time": [t.strftime("%Y-%m-%d %H:%M") for t in times],
            "temperature_2m": hourly.Variables(0).ValuesAsNumpy().tolist(),
            "precipitation": hourly.Variables(1).ValuesAsNumpy().tolist()
        }
        
        # Aggregate to daily summary for brevity
        df = pd.DataFrame(data)
        df['date'] = df['time'].apply(lambda x: x.split(' ')[0])
        daily_summary = df.groupby('date').agg({
            'temperature_2m': ['mean', 'min', 'max'],
            'precipitation': 'sum'
        }).round(1)
        
        # Reset index to make it JSON serializable
        daily_summary.columns = ['_'.join(col).strip() for col in daily_summary.columns.values]
        return daily_summary.to_dict(orient='index')
        
    except Exception as e:
        return f"Error fetching weather: {str(e)}"

@tool
def budget_estimator(flight_cost: float, hotel_price_per_night: float, num_nights: int, food_daily: float = 1000, shopping: float = 0):
    """
    Estimates the total budget for the trip.
    food_daily defaults to 1000 per person per day.
    """
    total_hotel = hotel_price_per_night * num_nights
    total_food = food_daily * (num_nights + 1)
    total = flight_cost + total_hotel + total_food + shopping
    
    breakdown = {
        "Flight Cost": flight_cost,
        "Total Hotel Cost": total_hotel,
        "Total Food Cost": total_food,
        "Shopping & Others": shopping,
        "Estimated Total Budget": total
    }
    return breakdown
