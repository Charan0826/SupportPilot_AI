import os
import re
from dotenv import load_dotenv
from google import genai

try:
    from .test_optimized_retrieval import (
        load_knowledge,
        load_policies,
        retrieve_policy
    )
    from .order_tools import get_order
    from .escalation_tools import create_support_ticket

except ImportError:
    from test_optimized_retrieval import (
        load_knowledge,
        load_policies,
        retrieve_policy
    )
    from order_tools import get_order
    from escalation_tools import create_support_ticket

def initialize_gemini():
    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        print("Gemini API key not found.")
        return None

    client = genai.Client(api_key=api_key)

    return client
def initialize_support_agent():
    knowledge = load_knowledge()

    policies = load_policies(knowledge)

    print("SupportPilot AI initialized successfully!")

    return policies
def answer_policy_question(question, policies):
    retrieved_policies = retrieve_policy(question, policies)

    if not retrieved_policies:
        return None

    policy_texts = []

    for score, heading, text in retrieved_policies:
        policy_texts.append(text)

    return "\n\n".join(policy_texts)
def generate_policy_answer(client, question, policy_text, conversation_history=None):

    formatted_history = format_conversation_history(
        conversation_history or []
    )

    prompt = f"""
    You are SupportPilot AI, a ShopEase customer support assistant.

    Previous Conversation:
    {formatted_history}

    Answer the customer's latest question using ONLY the policy information below.

    Rules:
    1. Do not invent information.
    2. Do not add facts that are not in the policy.
    3. Use previous conversation to understand follow-up questions.
    4. If the policy does not answer the question, say so.
    5. Give a clear and friendly answer.

    Policy Information:
    {policy_text}

    Current Customer Question:
    {question}
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text

def generate_order_answer(client, order_id, conversation_history=None):

    order_result = get_order(order_id)

    if not order_result["found"]:
        return f"Sorry, order {order_id} was not found."

    order_details = order_result["order"]

    formatted_history = format_conversation_history(
        conversation_history or []
    )

    prompt = f"""
    You are SupportPilot AI, a ShopEase customer support assistant.

    Previous Conversation:
    {formatted_history}

    Answer the customer using ONLY these verified order details:

    Order ID: {order_id}
    Customer: {order_details['customer']}
    Product: {order_details['product']}
    Status: {order_details['status']}
    Delivery: {order_details['delivery']}

    Rules:
    1. Never invent order information.
    2. Never change the order status.
    3. Never guess delivery dates or times.
    4. Use previous conversation to understand follow-up questions.
    5. Give a short, friendly response.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text


def generate_order_policy_answer(
    client,
    question,
    order_id,
    policy_text,
    conversation_history=None
):

    order_result = get_order(order_id)

    if not order_result["found"]:
        return f"Sorry, order {order_id} was not found."

    order_details = order_result["order"]

    formatted_history = format_conversation_history(
        conversation_history or []
    )

    prompt = f"""
    You are SupportPilot AI, a ShopEase customer support assistant.

    Previous Conversation:
    {formatted_history}

    Verified Order Details:
    Order ID: {order_id}
    Customer: {order_details['customer']}
    Product: {order_details['product']}
    Status: {order_details['status']}
    Delivery: {order_details['delivery']}

    Relevant ShopEase Policy:
    {policy_text}

    Current Customer Question:
    {question}

    Rules:
    1. Use verified order details for order status.
    2. Use the policy information for shipping and delivery rules.
    3. Never invent order information or delivery dates.
    4. If the order has not shipped, clearly say that
       an exact arrival date is not available.
    5. Use previous conversation to understand follow-up questions.
    6. Give a clear and friendly response.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text


def escalate_to_human(issue, order_id=None):
    ticket = create_support_ticket(issue, order_id)

    return (
        "I've created a support ticket for you.\n"
        f"Ticket ID: {ticket['ticket_id']}\n"
        f"Status: {ticket['status']}\n"
        "Our human support team can review your issue."
    )

def format_conversation_history(history):
    if not history:
        return "No previous conversation."

    conversation = []

    for message in history:
        role = message["role"].capitalize()
        content = message["message"]

        conversation.append(
            f"{role}: {content}"
        )

    return "\n".join(conversation)


if __name__ == "__main__":

    sample_history = [
        {
            "role": "user",
            "message": "Where is my order ORD1002?"
        },
        {
            "role": "assistant",
            "message": "Your Smart Watch order is processing."
        }
    ]

    result = format_conversation_history(sample_history)

    print(result)

# if __name__ == "__main__":
#     policies = initialize_support_agent()

#     client = initialize_gemini()

#     if client is None:
#         exit()

#     print("\nWelcome to SupportPilot AI!")
#     print("Type 'exit' to quit.")

#     while True:
#         question = input("\nCustomer: ")

#         if question.lower() == "exit":
#             print("Thank you for contacting ShopEase!")
#             break

#         # Detect order ID
#         match = re.search(r"\bORD\d+\b", question.upper())
#         order_id = match.group() if match else None

#         # Check for an explicit human-support request
#         human_keywords = [
#             "human",
#             "agent",
#             "representative",
#             "support person"
#         ]

#         if any(word in question.lower() for word in human_keywords):
#             answer = escalate_to_human(question, order_id)

#         elif order_id:
#             answer = generate_order_answer(client, order_id)

#         else:
#             policy_text = answer_policy_question(question, policies)

#             if policy_text:
#                 answer = generate_policy_answer(
#                     client,
#                     question,
#                     policy_text
#                 )
#             else:
#                 answer = (
#                     "Sorry, I couldn't find a relevant policy. "
#                     "You can ask to speak with a human support agent."
#                 )

#         print("\nSupportPilot AI:", answer)
