import chromadb
import os

from openai import OpenAI
from dotenv import load_dotenv
load_dotenv() # by default load env file from the current directory

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)
EMBED_MODEL = os.getenv("EMBED_MODEL")

#Get the embedding for the given text from the embedding model 
def get_embedding(text):
    """
    Get the embedding for the given text using the specified embedding model.
    """
    response = client.embeddings.create(
        model=os.getenv("EMBED_MODEL"),
        input=text
    )
    return response.data[0].embedding

chunks = {
    "c0" : "Leave policy - Maternity Leave\nMaternity Leave is 26 weeks of paid leave for the first 2 children",
    "c1" :  "Medical Policy - Maternity Cover\nHospitalization of childbirth is covered up to 75000 rupees",
    "c2" :  "Travel Expenses - Reimbursement\nSubmit expense claims within 30 days of trips.",
    "c3" :  "Tech Docs - Deployment Windows\nProduction deployment is applicable on tuesday and thursday between 11 am to 3 pm"
}

ids = list(chunks.keys())
documents = list(chunks.values())

embeddings = []
for s in documents:
    embedding = get_embedding(s)
    embeddings.append(embedding)

#chroma = chromadb.Client()
chroma = chromadb.PersistentClient(path="./chromadbStorage")
# company_collection = chroma.create_collection(
#     name="company_detail",
#     configuration={
#         "hnsw": {
#             "space" : "cosine"
#         }
#     }
# )
company_collection = chroma.get_or_create_collection(
    name="company_detail",
    configuration={
        "hnsw": {
            "space" : "cosine"
        }
    }
)

# company_collection.add(
#     ids=ids,
#     documents=documents,
#     embeddings=embeddings,
# )
company_collection.upsert(  # It will update if an Id is existing, otherwise it will insert a new record
    ids=ids,
    documents=documents,
    embeddings=embeddings,
)
query = "what is the production deployment allowed ?"
query_embedding = get_embedding(query)
result = company_collection.query(
    query_embeddings=[query_embedding],
    n_results=1
)
print(result["documents"][0])