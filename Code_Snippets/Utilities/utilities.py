import os
START_SEQUENCE = "\033[90m"  # Gray color for the start of the sequence]"
END_SEQUENCE = "\033[0m"  # Reset color for the end of the sequence
def log(text):
    """
    Logs the given text to the console if DEBUG is set to True in the .env file.
    """
    if os.getenv("DEBUG") == "True":
        print(f"   {START_SEQUENCE}{text}{END_SEQUENCE}")  # Print in gray color for better visibility