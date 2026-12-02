
# Mock ShopEase support ticket system

tickets = []


def create_support_ticket(issue, order_id=None):
    """Create a mock human-support escalation ticket."""

    ticket = {
        "ticket_id": f"SUP{len(tickets) + 1:04d}",
        "issue": issue,
        "order_id": order_id,
        "status": "Pending human support"
    }

    tickets.append(ticket)

    return ticket


# Test the function
if __name__ == "__main__":
    result = create_support_ticket(
        "Customer needs help with a delayed order.",
        "ORD1002"
    )

    print("Support ticket created!")
    print(result)
