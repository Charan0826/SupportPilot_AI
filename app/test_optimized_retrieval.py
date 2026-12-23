
import os
import numpy as np
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env")

client = genai.Client(api_key=api_key)


def load_knowledge():
    from pathlib import Path

    path = (
        Path(__file__).parent.parent
        / "data"
        / "knowledge_base.txt"
    )

    return path.read_text(encoding="utf-8")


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


def load_policies(knowledge):
    sections = [
        "1. SHIPPING POLICY",
        "2. RETURN POLICY",
        "3. REFUND POLICY",
        "4. ORDER TRACKING",
        "5. CUSTOMER SUPPORT",
    ]

    policies = []

    for i, heading in enumerate(sections):
        start = knowledge.find(heading)

        if start == -1:
            continue

        if i + 1 < len(sections):
            end = knowledge.find(sections[i + 1], start)

            if end == -1:
                end = len(knowledge)
        else:
            end = len(knowledge)

        policy_text = knowledge[start:end].strip()

        policies.append({
            "heading": heading,
            "text": policy_text,
            "embedding": get_embedding(policy_text)
        })

    return policies


def retrieve_policy(question, policies):
    question_embedding = get_embedding(question)

    scored_policies = []

    for policy in policies:
        score = cosine_similarity(
            question_embedding,
            policy["embedding"]
        )

        scored_policies.append((
            score,
            policy["heading"],
            policy["text"]
        ))

    scored_policies.sort(
        reverse=True,
        key=lambda item: item[0]
    )

    threshold = 0.58

    relevant_policies = [
        item for item in scored_policies
        if item[0] >= threshold
    ]

    return relevant_policies[:2]


def main():
    knowledge = load_knowledge()

    print("Loading policy embeddings...")

    try:
        policies = load_policies(knowledge)

        print("Policy embeddings loaded successfully!")
        print(f"Total policies: {len(policies)}")

        while True:
            question = input("\nCustomer (type exit to quit): ").strip()

            if question.lower() == "exit":
                print("Goodbye!")
                break

            if not question:
                continue

            question_embedding = get_embedding(question)

            scored_policies = []

            for policy in policies:
                score = cosine_similarity(
                    question_embedding,
                    policy["embedding"]
                )

                scored_policies.append((
                    score,
                    policy["heading"]
                ))

            scored_policies.sort(reverse=True)

            print("\n--- All Policy Similarity Scores ---")

            for score, heading in scored_policies:
                print(f"{heading}: {score:.4f}")

            results = retrieve_policy(question, policies)

            if not results:
                print(
                    "SupportPilot AI: Sorry, I couldn't find "
                    "a relevant policy."
                )
                continue

            print("\n--- Retrieved Policies ---")

            for score, heading, policy in results:
                print(f"\n{heading} (similarity: {score:.4f})")
                print(policy)

    except Exception as error:
        print("Retrieval failed:", error)


if __name__ == "__main__":
    main()
