try:
    from .database import insert_ticket, get_next_ticket_id
except ImportError:
    from database import insert_ticket, get_next_ticket_id


def create_support_ticket(issue, order_id=None):
    ticket_id = get_next_ticket_id()

    ticket = {
        "ticket_id": ticket_id,
        "issue": issue,
        "order_id": order_id,
        "status": "Pending human support"
    }

    insert_ticket(
        ticket_id,
        issue,
        order_id,
        "Pending human support"
    )

    return ticket


if __name__ == "__main__":
    result = create_support_ticket(
        "Customer needs help with a delayed order.",
        "ORD1002"
    )

    print("Support ticket created!")
    print(result)