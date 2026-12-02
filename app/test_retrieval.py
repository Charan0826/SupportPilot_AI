
from test_knowledge import load_knowledge, retrieve_policy


knowledge = load_knowledge()

tests = [
    (
        "Can I return an item?",
        "2. RETURN POLICY",
    ),
    (
        "How do I get my money back?",
        "3. REFUND POLICY",
    ),
    (
        "How long does shipping take?",
        "1. SHIPPING POLICY",
    ),
    (
        "How can I track my order?",
        "4. ORDER TRACKING",
    ),
    (
        "How can I contact customer support?",
        "5. CUSTOMER SUPPORT",
    ),
    (
        "What is your exchange policy?",
        None,
    ),
]

for question, expected in tests:
    result = retrieve_policy(question, knowledge)

    if expected is None:
        passed = result is None
    else:
        passed = result is not None and expected in result

    status = "PASS" if passed else "FAIL"
    print(f"{status}: {question}")

print("\nRetrieval tests completed.")
