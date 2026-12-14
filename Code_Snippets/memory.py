import os
import json
from datetime import datetime
from dotenv import load_dotenv
load_dotenv()

CHAT_FOLDER= os.getenv("CHAT_FOLDER")

def save_chat(path,messages):
    os.makedirs(CHAT_FOLDER, exist_ok=True)

    if path is None: # means new file
        fileName = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        path = os.path.join(CHAT_FOLDER, f"{fileName}.json")

    data = {
        "title": messages[0]["content"][:40],
        "updated": datetime.now().strftime("%Y-%m-%d %H-%M-%S"),
        "messages": messages
    }
    #Write to a temporary file firstm then replace the real file in one step
    temp_path = path + ".tmp"
    with open(temp_path, "w", encoding="utf-8") as f:
        json.dump(data,f,indent=2) # indent for beautify json file
    os.replace(temp_path, path)
    return path

def load_chat(path):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    return data
#List saved chats, most recently used first
def list_chats():
    if not os.path.exists(CHAT_FOLDER):
        return[]
    chats = []
    for chat_file_name in os.listdir(CHAT_FOLDER):
        if not chat_file_name.endswith(".json"):
            continue
        path = os.path.join(CHAT_FOLDER, chat_file_name)
        data = load_chat(path) # return dictionary
        if data is None:
            print(f"Skipped unreadbale chat file :{chat_file_name}")
            continue

        chats.append(
            {
                "path": path, 
                "title": data.get("title", "(untitled)"),
                "updated": data.get("updated", ""),
                "count": len(data["messages"]),
            }
        )
    chats.sort(key=lambda c: c["updated"], reverse=True)
    return chats