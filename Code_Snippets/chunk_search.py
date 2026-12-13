import os
import numpy
import json
from openai import OpenAI
from dotenv import load_dotenv
load_dotenv() # by default load env file from the current directory

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

EMBED_MODEL = os.getenv("EMBED_MODEL")
KB_FOLDER = os.getenv("KB_FOLDER")
VECTOR_STORE_FILE = os.getenv("VECTOR_STORE_FILE")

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

#Add embedding in the chunks    
def add_embeddings(chunks):
    """
    Add embeddings to the chunks using the specified embedding model.
    """
    for chunk in chunks:
        vector = get_embedding(chunk["text"])
        chunk["vector"] = vector
    return chunks

# search method to search the top_k chunks for a user query
def search(query, chunks, top_k=3):
    """
    Search for the most similar documents to the given query based on cosine similarity.
    """
    query_vector = get_embedding(query)
    results = []
    for chunk in chunks:
        score = cosine_similarity(query_vector, chunk["vector"])
        results.append({
            "score": score,
            "source": chunk["source"], 
            "chunk_id": chunk["chunk_id"],
            "text": chunk["text"],
            "size" : len(chunk["text"])
            }
        )
    results.sort(key=lambda x: x["score"], reverse=True)
    return results[:top_k]

# Take one file and create multiple chunks for it
def chunk_document(document):
    """
    Chunk the given document into smaller pieces of specified size.
    """
    chunks = []
    chunk_id = 0
    for part in document["text"].split("\n\n"):
        part = part.strip()  # Only add non-empty chunks
        if part:
            chunks.append({
                "source": document["source"],
                "chunk_id": chunk_id,
                "text": part
            })
            chunk_id += 1
    return chunks

# create chunks method to create chunks from the documents
def create_chunks():
    """
    Create chunks from the documents in the knowledge base folder.
    """
    documents = load_documents()
    chunks = []
    for document in documents:
       chunks.extend(chunk_document(document))
    return chunks

def test(user_query, chunks, top_k=3):
    """
    Test the search functionality with a user query and print the results.
    """
    print(f"User Query: {user_query}\n")
    results = search(user_query, chunks, top_k)
    for r in results:
        print(f"Score: {r['score']:.2f} - {r['source']} - {r['size']} characters")
        print(f"text: {r['text']}\n")

def save_vector_store(chunks):
    with open(VECTOR_STORE_FILE, "w", encoding="utf-8") as f:
        json.dump(chunks, f, indent =4)

def load_vector_store():
    with open(VECTOR_STORE_FILE, "r", encoding="utf-8") as f:
        return json.load(f) # return the chunks

#Let's start testing

#print(f"We have embedded {len(chunks)} chunks from our knowledge base.\n")

def load_chunks():
    if os.path.exists(VECTOR_STORE_FILE):
        chunks = load_vector_store()
        print(f"Loaded {len(chunks)} chunks from the vector store file {VECTOR_STORE_FILE}")
    else:
        chunks = create_chunks()
        chunks = add_embeddings(chunks)
        save_vector_store(chunks)
        print(f"Created and embedded {len(chunks)} chunks and saved to the vector store file {VECTOR_STORE_FILE}")
    return chunks

chunks = load_chunks()

user_query = "What are the benefits of sick leave?"

test(user_query, chunks, 3)