
import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai


def load_knowledge():
    knowledge_path = (
        Path(__file__).parent.parent
        / "data"
        / "knowledge_base.txt"
    )

    with open(knowledge_path, "r", encoding="utf-8") as file:
        return file.read()




def retrieve_policy(question, knowledge):
    question = question.lower()
    policies = []

    if any(word in question for word in [
        "return", "send back", "send a product back",
        "give back", "product back", "item back"
    ]):
        start = knowledge.find("2. RETURN POLICY")
        end = knowledge.find("3. REFUND POLICY")

        if start != -1 and end != -1:
            policies.append(knowledge[start:end].strip())

    if any(word in question for word in [
        "refund", "money back", "reimburse"
    ]):
        start = knowledge.find("3. REFUND POLICY")
        end = knowledge.find("4. ORDER TRACKING")

        if start != -1 and end != -1:
            policies.append(knowledge[start:end].strip())

    if any(word in question for word in [
        "shipping", "delivery", "dispatch", "ship"
    ]):
        start = knowledge.find("1. SHIPPING POLICY")
        end = knowledge.find("2. RETURN POLICY")

        if start != -1 and end != -1:
            policies.append(knowledge[start:end].strip())

    if any(word in question for word in [
        "track", "tracking", "order status"
    ]):
        start = knowledge.find("4. ORDER TRACKING")
        end = knowledge.find("5. CUSTOMER SUPPORT")

        if start != -1 and end != -1:
            policies.append(knowledge[start:end].strip())

    if any(word in question for word in [
        "contact", "support email", "email address"
    ]):
        start = knowledge.find("5. CUSTOMER SUPPORT")

        if start != -1:
            policies.append(knowledge[start:].strip())

    if not policies:
        return None

    return "\n\n".join(policies)



def main():
    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        print("Error: Gemini API key not found.")
        return

    client = genai.Client(api_key=api_key)
    knowledge = load_knowledge()

    question = input("Customer: ").strip()

    policy = retrieve_policy(question, knowledge)
    print("\n--- Retrieved Policy ---")
    print(policy)
    print("------------------------\n")

    if policy is None:
        print("SupportPilot AI: Sorry, I couldn't find a relevant policy.")
        return

    prompt = f"""
You are SupportPilot AI, a customer support assistant for ShopEase.

Answer the customer's question using ONLY the company information below.
Do not invent policies or facts.
If the information does not answer the question, say that you cannot
confirm the answer from the available policy.

Company information:
{policy}

Customer question:
{question}
"""

    try:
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
