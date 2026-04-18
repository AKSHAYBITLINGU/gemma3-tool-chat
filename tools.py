import urllib.request
import urllib.parse
import json
import ssl

# Create an unverified SSL context to avoid certificate errors in some environments
ssl_context = ssl._create_unverified_context()

# tool 1 for weather
def get_current_weather(city: str, unit: str = "celsius") -> str:
    """Gets the current temperature for a given city using open-meteo API."""
    try:
        # Geocode the city to get latitude and longitude
        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={urllib.parse.quote(city)}&count=1"
        geo_req = urllib.request.Request(geo_url, headers={'User-Agent': 'Gemma4ToolCalling/1.0'})
        with urllib.request.urlopen(geo_req, context=ssl_context) as response:
            geo_data = json.loads(response.read().decode('utf-8'))

        if "results" not in geo_data or not geo_data["results"]:
            return f"Could not find coordinates for city: {city}."

        location = geo_data["results"][0]
        lat = location["latitude"]
        lon = location["longitude"]
        country = location.get("country", "")

        # Fetch the weather
        temp_unit = "fahrenheit" if unit.lower() == "fahrenheit" else "celsius"
        weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,wind_speed_10m&temperature_unit={temp_unit}"
        weather_req = urllib.request.Request(weather_url, headers={'User-Agent': 'Gemma4ToolCalling/1.0'})
        with urllib.request.urlopen(weather_req, context=ssl_context) as response:
            weather_data = json.loads(response.read().decode('utf-8'))

        if "current" in weather_data:
            current = weather_data["current"]
            temp = current["temperature_2m"]
            wind = current["wind_speed_10m"]
            temp_unit_str = weather_data["current_units"]["temperature_2m"]
            wind_unit_str = weather_data["current_units"]["wind_speed_10m"]

            return f"The current weather in {city.title()} ({country}) is {temp}{temp_unit_str} with wind speeds of {wind}{wind_unit_str}."
        else:
            return f"Weather data for {city} is unavailable from the API."

    except Exception as e:
        return f"Error fetching weather for {city}: {e}"

# tool 2 for current time
def get_current_time(timezone: str) -> str:
    """Gets the current time for a specific timezone (e.g., 'Europe/London' or 'America/New_York')."""
    try:
        # Utilizing TimeAPI.io as a more stable alternative
        url = f"https://timeapi.io/api/Time/current/zone?timeZone={urllib.parse.quote(timezone)}"
        req = urllib.request.Request(url, headers={'User-Agent': 'Gemma4ToolCalling/1.0', 'Accept': 'application/json'})
        with urllib.request.urlopen(req, context=ssl_context) as response:
            data = json.loads(response.read().decode('utf-8'))

        time_str = data.get("time")
        date_str = data.get("date")

        if time_str and date_str:
            return f"The current time in {timezone} is {time_str} on {date_str}."
        return f"Could not fetch time for {timezone}."

    except Exception as e:
        return f"Error fetching time for {timezone}. Make sure to use a valid timezone like 'America/New_York'. API Error: {e}"

# tool 3 for converting currency
def convert_currency(amount: float, from_currency: str, to_currency: str) -> str:
    """Converts a specific amount from one currency to another."""
    from_currency = from_currency.upper()
    to_currency = to_currency.upper()

    try:
        url = f"https://api.exchangerate-api.com/v4/latest/{from_currency}"
        req = urllib.request.Request(url, headers={'User-Agent': 'Gemma4ToolCalling/1.0'})
        with urllib.request.urlopen(req, context=ssl_context) as response:
            data = json.loads(response.read().decode('utf-8'))

        rates = data.get("rates", {})
        if to_currency not in rates:
            return f"Error: Currency code '{to_currency}' is not supported or invalid."

        rate = rates[to_currency]
        converted = float(amount) * rate
        return f"{amount} {from_currency} is equal to {converted:.2f} {to_currency} (Rate: {rate})."

    except Exception as e:
        return f"Error converting currency: {e}"

TOOL_FUNCTIONS = {
    "convert_currency": convert_currency,
    "get_current_time": get_current_time,
    "get_current_weather": get_current_weather
}