from openai import OpenAI
from dotenv import load_dotenv
from tools import TOOLS, run_tool
from Utilities.utilities import log
from types import SimpleNamespace
import os
import json

load_dotenv() # by default load env file from the current directory

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

messages = []
# Safety limit on the number of steps to prevent infinite loops (chain calling)
MAX_STEPS = 5
messages.append(
    {
        "role": "system",
        "content": "Act like a very {Engineer, Developer, Designer, Doctor} agent and respond always under 100 words."
                   "you are a helpful for Employees related to hiring process hr docs leave policy medical policy and more these like stuff"
                   "Do not use outside knowledge outside any effect use current knowledge"
                   "If you didn't find answer related to leaves and stuff for the employee ask directly nothing foudn from database"
                   "keep answer under 100 words"
    }
)

def stream_chat(history):
    """
    Streams the chat response from the model and collects any tool calls.
    """
    stream = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=history,
        tools=TOOLS, 
        stream=True
    )
    full_response = ""
    calls = {}
    label_printed = False
    # Streaming started 
    try:
        for chunk in stream:
            if not chunk.choices:
                continue

            delta = chunk.choices[0].delta
            # 1. Content streaming: Do we have messages (content) from the LLM
            if delta.content:
                if not label_printed:
                    print("Assistant: ", end="", flush=True)
                    label_printed = True
                print(delta.content, end="", flush=True)
                full_response += delta.content

            # 2. Tool call streaming: Do we have tool calls from the LLM
            for tc in (delta.tool_calls or []):
                obj = calls.setdefault(tc.index, SimpleNamespace(id= None, function=SimpleNamespace(name="", arguments="")))
                if tc.id:
                    obj.id = tc.id
                if tc.function and tc.function.name:
                    obj.function.name += tc.function.name
                if tc.function and tc.function.arguments:
                    obj.function.arguments += tc.function.arguments
    except KeyboardInterrupt:
        print("\nStreaming interrupted by user.")
        calls = {}  # Clear any collected tool calls on interruption
    
    if label_printed:
        print()  # New line after the assistant's response

    calls_list = []
    for key in sorted(calls):
        calls_list.append(calls[key])
    return full_response, calls_list



def build_tool_calls_payload(tool_calls):
    # Converts our collected tool calls into the dict format expected by the API inside and assistant message
    payload = []
    for tool_call in tool_calls:
        tool_call_dict = {
            "id": tool_call.id,
            "type": "function",
            "function": {
                "name": tool_call.function.name,
                "arguments": tool_call.function.arguments
            }
        }
        payload.append(tool_call_dict)
    return payload

while True:

    user_input = input("\nPRANAV: ")

    if user_input.lower() in ["exit", "quit", "bye", "goodbye"]:
        print("Exiting the chat. Goodbye!")
        break
    messages.append(
        {
            "role": "user",
            "content": user_input
        }
    )
#Chained Tool Calling
    for step in range(MAX_STEPS):
        full_response, tool_calls = stream_chat(messages)
       # msg = response.choices[0].message
        if not tool_calls:
            break
        log(f"Step {step + 1}: model requested {len(tool_calls)} tool call(s).")
        messages.append({
                "role": "assistant",
                "content": full_response,
                "tool_calls" : build_tool_calls_payload(tool_calls) 
           })

        for tool_call in tool_calls:
            result = run_tool(tool_call)
            messages.append(
                {
                    "role": "tool",
                    "tool_id": tool_call.id,
                    "content": str(result)
                }
            )
    else:
        #Ran out of steps: The model never gave the final answer
        fallback = "Sorry, I could not finish the within the step limit."
        messages.append(
            {
                "role": "assistant",
                "content": fallback
            }
        )
        print("Assistant: " + fallback)
        continue

    
            

    
   
