import os
import numpy
from openai import OpenAI
from dotenv import load_dotenv
load_dotenv() # by default load env file from the current directory

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

EMBED_MODEL = os.getenv("EMBED_MODEL")
KB_FOLDER = os.getenv("KB_FOLDER")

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

#Cosine Similarity between two vectors
def cosine_similarity(A,B):
    """
    Calculate the cosine similarity between two vectors.
    """
    dot_product = numpy.dot(A, B)
    norm_a = numpy.linalg.norm(A)
    norm_b = numpy.linalg.norm(B)
    return dot_product / (norm_a * norm_b) if norm_a and norm_b else 0.0

#Load the documents
def load_documents(folder = KB_FOLDER): # isn't we need to close file check this
    """
    Load all text documents from the specified folder.
    """
    documents = []
    for filename in sorted(os.listdir(folder)):
        if not filename.endswith(".txt"):
            continue
        path = os.path.join(folder, filename)
        with open(path, "r", encoding="utf-8") as f:
            documents.append({"source": filename, "text": f.read()})
    return documents

#Add embedding in the documents
def add_embeddings(documents):
    """
    Add embeddings to the documents using the specified embedding model.
    """
    for document in documents:
        vector = get_embedding(document["text"])
        document["vector"] = vector
    return documents

# search method to search the top_k documents for a user query
def search(query, documents, top_k=3):
    """
    Search for the most similar documents to the given query based on cosine similarity.
    """
    query_vector = get_embedding(query)
    results = []
    for document in documents:
        score = cosine_similarity(query_vector, document["vector"])
        results.append({
            "score": score,
            "source": document["source"], 
            "text": document["text"],
            "size" : len(document["text"])
            }
        )
    results.sort(key=lambda x: x["score"], reverse=True)
    return results[:top_k]

def test(user_query, documents, top_k=3):
    """
    Test the search functionality with a user query and print the results.
    """
    print(f"User Query: {user_query}\n")
    results = search(user_query, documents, top_k)
    for r in results:
        print(f"Score: {r['score']:.2f} - {r['source']} - {r['size']} characters")

#Let's start testing
documents = load_documents()
documents = add_embeddings(documents)

print(f"We have embedded {len(documents)} documents.\n")

user_query = "How many days I will get for Sick leave ?"

test(user_query, documents, 3)