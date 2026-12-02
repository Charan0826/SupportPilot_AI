
import os
from dotenv import load_dotenv
from google import genai

from order_tools import get_order


def main():
    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        print("Gemini API key not found.")
        return

    client = genai.Client(api_key=api_key)

    chat = client.chats.create(
        model="gemini-3.5-flash-lite",
        config={
            "tools": [get_order],
            "system_instruction": """
            You are SupportPilot AI, a ShopEase customer support assistant.

            When a customer asks about an order, use the get_order tool.

            Rules:
            1. Never invent order details.
            2. If found is False, clearly say the order was not found.
            3. If found is True, answer using only the returned order details.
            4. Never guess delivery dates or order statuses.
            """
        }
    )

    question = input("Customer: ")

    try:
        response = chat.send_message(question)
        print("\nSupportPilot AI:", response.text)

    except Exception as error:
        print("Something went wrong:", error)


if __name__ == "__main__":
    main()
