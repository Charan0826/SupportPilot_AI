
from test_semantic_retrieval import load_knowledge, retrieve_policy


def main():
    knowledge = load_knowledge()

    tests = [
        {
            "question": "When will my refund be processed?",
            "expected": "3. REFUND POLICY"
        },
        {
            "question": "How can I send a product back?",
            "expected": "2. RETURN POLICY"
        },
        {
            "question": "Where can I find my tracking information?",
            "expected": "4. ORDER TRACKING"
        },
        {
            "question": "How long does shipping take?",
            "expected": "1. SHIPPING POLICY"
        },
        {
            "question": "What payment methods do you accept?",
            "expected": None
        },
        {
            "question": "What is your exchange policy?",
            "expected": None
        }
    ]

    passed = 0

    print("\nStarting RAG retrieval evaluation...\n")

    for test in tests:
        question = test["question"]
        expected = test["expected"]

        results = retrieve_policy(question, knowledge)

        if expected is None:
            success = len(results) == 0
        else:
            success = (
                len(results) > 0
                and results[0][1] == expected
            )

        if success:
            passed += 1
            print(f"PASS: {question}")
        else:
            print(f"FAIL: {question}")

    total = len(tests)

    print("\nEvaluation completed.")
    print(f"Passed: {passed}/{total}")
    print(f"Failed: {total - passed}/{total}")


if __name__ == "__main__":
    main()
