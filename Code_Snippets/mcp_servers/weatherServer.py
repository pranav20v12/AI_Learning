import requests
from fastmcp import FastMCP

mcp = FastMCP("Utility Server")

@mcp.tool()  # decorator
def get_city_weather(city: str):
    """Return the current weather for a given city."""
    url = f"https://wttr.in/{city}?format=3"
    response = requests.get(url, timeout=10)
    response.raise_for_status()  # Raise an exception for HTTP errors
    return response.text 

mcp.run(show_banner=False)