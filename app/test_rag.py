
import os
from dotenv import load_dotenv
from google import genai

from test_semantic_retrieval import (
    load_knowledge,
    retrieve_policy
)


def main():
    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        print("Error: Gemini API key not found.")
        return

    client = genai.Client(api_key=api_key)

    knowledge = load_knowledge()
    question = input("Customer: ").strip()

    try:
        results = retrieve_policy(question, knowledge)

        if not results:
            print(
                "\nSupportPilot AI: Sorry, I couldn't find "
                "a relevant policy to answer your question."
            )
            return

        context = "\n\n".join(
            policy for score, heading, policy in results
        )

        prompt = f"""
You are SupportPilot AI, a customer support assistant for ShopEase.

Answer the customer's question using ONLY the policy information
provided below.

Rules:
- Do not invent policies or facts.
- If the information does not answer the question, say so.
- Keep the answer clear and concise.

Policy information:
{context}

Customer question:
{question}

Answer:
"""

        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=prompt
        )

        print("\nSupportPilot AI:", response.text)

    except Exception as error:
        print("Sorry, something went wrong.")
        print("Error:", error)


if __name__ == "__main__":
    main()
