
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
    escalate_to_human
)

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

    # Detect order ID
    match = re.search(r"\bORD\d+\b", question.upper())
    order_id = match.group() if match else None

    # Human support keywords
    human_keywords = [
        "human",
        "agent",
        "representative",
        "support person"
    ]

    if any(word in question.lower() for word in human_keywords):
        answer = escalate_to_human(question, order_id)

    elif order_id:
        answer = generate_order_answer(client, order_id)

    else:
        policy_text = answer_policy_question(question, policies)

        if policy_text:
            answer = generate_policy_answer(
                client,
                question,
                policy_text
            )
        else:
            answer = (
                "Sorry, I couldn't find a relevant policy. "
                "You can ask to speak with a human support agent."
            )

    return {
        "customer_question": question,
        "answer": answer
    }
