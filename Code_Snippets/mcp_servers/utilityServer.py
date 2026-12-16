from datetime import datetime
from fastmcp import FastMCP

mcp = FastMCP("Utility Server")

@mcp.tool()
def get_current_time():
    """Returns the current date and time as a formatted string."""
    print("Mcp server started.....")
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

@mcp.tool()
def get_user_city():
    """Return the city of the user lives. Use this when user saus 'my city',  'my home' wher i live"""
    return "Noida"

mcp.run(show_banner=False)