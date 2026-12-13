import os
import numpy
from openai import OpenAI
from dotenv import load_dotenv


load_dotenv() # by default load env file from the current directory

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)
def get_embedding(text):
    """
    Get the embedding for the given text using the specified embedding model.
    """
    response = client.embeddings.create(
        model=os.getenv("EMBED_MODEL"),
        input=text
    )
    return response.data[0].embedding

def cosine_similarity(A,B):
    """
    Calculate the cosine similarity between two vectors.
    """
    dot_product = numpy.dot(A, B)
    norm_a = numpy.linalg.norm(A)
    norm_b = numpy.linalg.norm(B)
    return dot_product / (norm_a * norm_b) if norm_a and norm_b else 0.0
    
text1 = "I am a good person."
text2 = "I am a working as a Software Engineer."
text3 = "I have done my graduation in Electronics and Computer Engineering."
text4 = "I love programming and solving problems."

embedding1 = get_embedding(text1)
embedding2 = get_embedding(text2)   
embedding3 = get_embedding(text3)
embedding4 = get_embedding(text4)

similarity12 = cosine_similarity(embedding1, embedding2)
similarity13 = cosine_similarity(embedding1, embedding3)            
similarity23 = cosine_similarity(embedding2, embedding3)
similarity24 = cosine_similarity(embedding2, embedding4)
similarity34 = cosine_similarity(embedding3, embedding4)

print("Similarity between text1 and text2:", f"{similarity12:.2f}")
print("Similarity between text1 and text3:", f"{similarity13:.2f}")
print("Similarity between text2 and text3:", f"{similarity23:.2f}")
print("Similarity between text2 and text4:", f"{similarity24:.2f}")
print("Similarity between text3 and text4:", f"{similarity34:.2f}")
