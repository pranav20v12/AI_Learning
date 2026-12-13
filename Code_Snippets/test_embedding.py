from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv() # by default load env file from the current directory

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

response = client.embeddings.create(
    model=os.getenv("EMBED_MODEL"),
    input="I am a good person."
)  

print(len(response.data[0].embedding))
