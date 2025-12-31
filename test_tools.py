from tools import flight_search, hotel_recommendation, place_discovery, weather_forecast, budget_estimator
import json

def test_tools():
    print("--- Testing Flight Search ---")
    flights = flight_search.invoke({"source": "Delhi", "destination": "Goa"})
    print(f"Flights from Delhi to Goa: {len(flights)} found")
    if isinstance(flights, list):
        print(f"Cheapest flight: {flights[0]}")
    
    print("\n--- Testing Hotel Recommendation ---")
    hotels = hotel_recommendation.invoke({"city": "Goa", "min_stars": 4, "max_price": 5000})
    print(f"Hotels in Goa (4+ stars, <5000): {len(hotels)} found")
    if isinstance(hotels, list):
        print(f"Top recommendation: {hotels[0]}")
    
    print("\n--- Testing Place Discovery ---")
    places = place_discovery.invoke({"city": "Goa", "place_type": "beach"})
    print(f"Beaches in Goa: {len(places)} found")
    if isinstance(places, list):
        print(f"Top beach: {places[0]}")
    
    print("\n--- Testing Weather Forecast ---")
    # Coordinates for Goa approximately
    # Using current dates (around Dec 2025)
    weather = weather_forecast.invoke({
        "latitude": 15.2993, 
        "longitude": 73.9844, 
        "start_date": "2025-12-28", 
        "end_date": "2025-12-30"
    })
    if isinstance(weather, str):
        print(f"Weather error: {weather}")
    else:
        print(f"Weather summary keys: {list(weather.keys())}")
    
    print("\n--- Testing Budget Estimator ---")
    budget = budget_estimator.invoke({
        "flight_cost": 5000, 
        "hotel_price_per_night": 3000, 
        "num_nights": 3
    })
    print(f"Estimated budget: {budget['Estimated Total Budget']}")

if __name__ == "__main__":
    test_tools()
