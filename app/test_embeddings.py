
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("Error: Gemini API key not found.")
else:
    client = genai.Client(api_key=api_key)

    text = "Customers can return unused items within 7 days."

    try:
        result = client.models.embed_content(
            model="gemini-embedding-001",
            contents=text
        )

        embedding = result.embeddings[0].values

        print("Embedding generated successfully!")
        print("Number of dimensions:", len(embedding))
        print("First 5 values:", embedding[:5])

    except Exception as error:
        print("Embedding test failed.")
        print("Error:", error)
