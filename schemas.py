tools_schemas = [
    {
        "type": "function",
        "function": {
            "name": "get_current_weather",
            "description": "Gets the current temperature for a given city.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "The city name, e.g. Tokyo"
                    },
                    "unit": {
                        "type": "string",
                        "enum": ["celsius", "fahrenheit"]
                    }
                },
                "required": ["city"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Gets the current time for a specific timezone.",
            "parameters": {
                "type": "object",
                "properties": {
                    "timezone": {
                        "type": "string",
                        "description": "The timezone to get the time for, e.g., 'Europe/London' or 'America/New_York'."
                    }
                },
                "required": ["timezone"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "convert_currency",
            "description": "Converts a specific amount from one currency to another.",
            "parameters": {
                "type": "object",
                "properties": {
                    "amount": {
                        "type": "number",
                        "description": "The amount to convert."
                    },
                    "from_currency": {
                        "type": "string",
                        "description": "The 3-letter currency code to convert from, e.g., 'USD' or 'EUR'."
                    },
                    "to_currency": {
                        "type": "string",
                        "description": "The 3-letter currency code to convert to, e.g., 'JPY' or 'GBP'."
                    }
                },
                "required": ["amount", "from_currency", "to_currency"]
            }
        }
    }
]