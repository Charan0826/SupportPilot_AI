
import re
from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from app.support_agent import (
    initialize_gemini,
    initialize_support_agent,
    answer_policy_question,
    generate_policy_answer,
    generate_order_answer,
    generate_order_policy_answer,
    escalate_to_human
)
from app.database import save_chat_message, get_chat_history
app = FastAPI(
    title="SupportPilot AI",
    description="AI-powered customer support API",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request structure
class ChatRequest(BaseModel):
    question: str
    conversation_id: str = "CONV001"


# Initialize SupportPilot AI
client = initialize_gemini()
policies = initialize_support_agent()


@app.get("/")
def home():
    return {
        "message": "Welcome to SupportPilot AI API!"
    }


@app.post("/chat")
def chat(request: ChatRequest):

    question = request.question
    conversation_id = request.conversation_id

    # Retrieve previous conversation BEFORE saving current question
    history = get_chat_history(conversation_id)

    # Detect order ID in current question
    match = re.search(r"\bORD\d+\b", question.upper())
    order_id = match.group() if match else None

    # If no order ID is found, check previous messages
    if not order_id:
        for message in reversed(history):
            previous_match = re.search(
                r"\bORD\d+\b",
                message["message"].upper()
            )

            if previous_match:
                order_id = previous_match.group()
                break

    # Save current user message
    save_chat_message(
        conversation_id,
        "user",
        question
    )

    human_keywords = [
        "human",
        "agent",
        "representative",
        "support person"
    ]

    if any(word in question.lower() for word in human_keywords):

        answer = escalate_to_human(question, order_id)

    elif order_id:

        policy_keywords = [
            "shipping",
            "delivery",
            "arrive",
            "arrival",
            "refund",
            "return",
            "tracking",
            "track"
        ]

        if any(word in question.lower() for word in policy_keywords):

            policy_text = answer_policy_question(
                question,
                policies
            )

            if policy_text:
                answer = generate_order_policy_answer(
                    client,
                    question,
                    order_id,
                    policy_text,
                    history
                )
            else:
                answer = generate_order_answer(
                    client,
                    order_id,
                    history
                )

        else:
            answer = generate_order_answer(
                client,
                order_id,
                history
            )

    else:

        policy_text = answer_policy_question(question, policies)

        if policy_text:
            answer = generate_policy_answer(
                client,
                question,
                policy_text,
                history
            )
        else:
            answer = (
                "Sorry, I couldn't find a relevant policy. "
                "You can ask to speak with a human support agent."
            )

    # Save assistant response
    save_chat_message(
        conversation_id,
        "assistant",
        answer
    )

    return {
        "customer_question": question,
        "answer": answer
    }
@app.get("/history/{conversation_id}")
def chat_history(conversation_id: str):

    history = get_chat_history(conversation_id)

    return {
        "conversation_id": conversation_id,
        "messages": history
    }