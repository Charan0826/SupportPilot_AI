
import os
from dotenv import load_dotenv
from google import genai

from test_optimized_retrieval import (
    load_knowledge,
    load_policies,
    retrieve_policy
)


def main():
    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        print("Gemini API key not found.")
        return

    client = genai.Client(api_key=api_key)

    knowledge = load_knowledge()

    print("Loading policy embeddings...")
    policies = load_policies(knowledge)
    print("Policy embeddings loaded successfully!")

    while True:
        question = input("\nCustomer (type exit to quit): ").strip()

        if question.lower() == "exit":
            print("Goodbye!")
            break

        if not question:
            continue

        try:
            results = retrieve_policy(question, policies)

            if not results:
                print(
                    "\nSupportPilot AI: Sorry, I couldn't "
                    "find a relevant policy to answer your question."
                )
                continue

            context = "\n\n".join(
                policy for score, heading, policy in results
            )

            prompt = f"""
You are SupportPilot AI, a customer support assistant for ShopEase.

Answer the customer's question using ONLY the policy information below.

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
                model="gemini-3.5-flash-lite",
                contents=prompt
            )

            print("\nSupportPilot AI:", response.text)

        except Exception as error:
            error_message = str(error)

            if "503" in error_message or "UNAVAILABLE" in error_message:
                print(
                    "\nSupportPilot AI: I'm temporarily unable "
                    "to generate a response. Please try again shortly."
                )
            else:
                print("\nSomething went wrong:", error)


if __name__ == "__main__":
    main()
