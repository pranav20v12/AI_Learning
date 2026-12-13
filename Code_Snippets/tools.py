from datetime import datetime
from Utilities.utilities import log
from rag import search
import requests
import json

def get_current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def get_city_weather(city: str):
    url = f"https://wttr.in/{city}?format=3"
    response = requests.get(url, timeout=10)
    response.raise_for_status()  # Raise an exception for HTTP errors
    return response.text 

def get_user_city():
    return "Noida"

def search_knowledge_base(query: str):
    results = search(query, top_k=2)
    log(f" Knowledge base search: {query}")
    for r in results:
        log(f"    {r['score']:.2f} - {r['source']}  #{r['chunk_id']}")

    blocks = []
    for r in results:
        sourceFileName = r['source']
        chunkId = r['chunk_id']
        chunkText = r['text']

        header = f"[{sourceFileName} #{chunkId}]"
        block = f"{header}\n{chunkText}"
        blocks.append(block)
    return "\n\n".join(blocks)


def run_tool(tool_call):
    function_name = tool_call.function.name
    function_args = {}
    log(f"Tool Call: {tool_call.function.name} with arguments: {tool_call.function.arguments}")
    try:
        function_args = json.loads(tool_call.function.arguments or "{}")
        fn = FUNCTION_NAME_TO_FUNCTION_MAP[function_name]
        result = fn(**function_args)
    except Exception as e:
        result = f"Error executing {function_name}: {str(e)}"
    log(f" ### Result: {result}")
    return result

#Tools = [{}, {}]
TOOLS = [
    {
        "type" : "function",
        "function" : {
            "name" : "get_current_time",
            "description" : "Return the current date and time in YYYY-MM-DD HH:MM:SS format.",
            "parameters" : {
                "type" : "object",
                "properties" : {},
                "required" : []
            }
        }
    },
    {
        "type" : "function",
        "function" : {
            "name" : "get_city_weather",
            "description" : "Return the current weather for a given city.",
            "parameters" : {
                "type" : "object",
                "properties" : {
                    "city" : {
                        "type" : "string",
                        "description" : "The name of the city to get the weather for."
                    }
                },
                "required" : ["city"]
            }
        }
    },
    {
        "type" : "function",
        "function" : {
            "name" : "get_user_city",
            "description" : "Return the city of the user.",
            "parameters" : {
                "type" : "object",
                "properties" : {},
                "required" : []
            }
        }
    },
    {
        "type" : "function",
        "function" : {
            "name": "search_knowledge_base",
            "description" : "Searches the Company Knowledge base: leave, medical, hr, tech_docs, rca, travel expenses. Use this knowledge for any question about the company. Return the most relevant passage with its source.",
            "parameters": {
                "type" : "object",
                "properties": {
                    "query":{
                        "type":"string",
                        "description": "The user's question, rewritten as a short, self contained search query."
                    }
                },
                "required": ["query"],
            }
        }
    }
]

FUNCTION_NAME_TO_FUNCTION_MAP   = {
    "get_current_time" : get_current_time,
    "get_city_weather" : get_city_weather,
    "get_user_city" : get_user_city,
    "search_knowledge_base" : search_knowledge_base
}