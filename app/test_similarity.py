
import os
import numpy as np
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env")

client = genai.Client(api_key=api_key)


def get_embedding(text):
    result = client.models.embed_content(
        model="gemini-embedding-001",
        contents=text
    )
    return np.array(result.embeddings[0].values)


def cosine_similarity(a, b):
    return np.dot(a, b) / (
        np.linalg.norm(a) * np.linalg.norm(b)
    )


question = "Can I return an item?"

similar_questions = [
    "How can I send a product back?",
    "What is your shipping policy?",
    "How long does delivery take?",
]

question_embedding = get_embedding(question)

for text in similar_questions:
    text_embedding = get_embedding(text)

    score = cosine_similarity(
        question_embedding,
        text_embedding
    )

    print(f"{text}")
    print(f"Similarity: {score:.4f}\n")
