import sqlite3
def get_connection():
    connection = sqlite3.connect("supportpilot.db")
    return connection

def create_tables():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id TEXT PRIMARY KEY,
            customer TEXT,
            product TEXT,
            status TEXT,
            delivery TEXT
        )
    """)
    # Tickets table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS tickets (
        ticket_id TEXT PRIMARY KEY,
        issue TEXT,
        order_id TEXT,
        status TEXT
        )
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS chat_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        conversation_id TEXT,
        role TEXT,
        message TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    connection.commit()
    connection.close()

    print("Orders table created successfully!")

def insert_order(order_id, customer, product, status, delivery):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT OR REPLACE INTO orders
        (order_id, customer, product, status, delivery)
        VALUES (?, ?, ?, ?, ?)
    """, (order_id, customer, product, status, delivery))

    connection.commit()
    connection.close()

    print(f"Order {order_id} inserted successfully!")

def get_order_from_db(order_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM orders WHERE order_id = ?",
        (order_id,)
    )

    order = cursor.fetchone()

    connection.close()

    return order

def get_order(order_id):
    order = get_order_from_db(order_id)

    if order is None:
        return {
            "found": False,
            "message": "No order found with this order ID."
        }

    return {
        "found": True,
        "order": {
            "customer": order[1],
            "product": order[2],
            "status": order[3],
            "delivery": order[4]
        }
    }

def insert_ticket(ticket_id, issue, order_id, status):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO tickets (ticket_id, issue, order_id, status)
        VALUES (?, ?, ?, ?)
    """, (ticket_id, issue, order_id, status))

    connection.commit()
    connection.close()

    print(f"Ticket {ticket_id} saved successfully!")

def get_ticket(ticket_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM tickets WHERE ticket_id = ?",
        (ticket_id,)
    )

    ticket = cursor.fetchone()

    connection.close()

    if ticket is None:
        return None

    return {
        "ticket_id": ticket[0],
        "issue": ticket[1],
        "order_id": ticket[2],
        "status": ticket[3]
    }

def get_next_ticket_id():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT ticket_id
        FROM tickets
        ORDER BY ticket_id DESC
        LIMIT 1
    """)

    last_ticket = cursor.fetchone()
    connection.close()

    if last_ticket is None:
        return "SUP0001"

    last_number = int(last_ticket[0][3:])

    return f"SUP{last_number + 1:04d}"

def save_chat_message(conversation_id, role, message):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO chat_history
        (conversation_id, role, message)
        VALUES (?, ?, ?)
    """, (conversation_id, role, message))

    connection.commit()
    connection.close()

    print(f"{role} message saved successfully!")

def get_chat_history(conversation_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT role, message, created_at
        FROM chat_history
        WHERE conversation_id = ?
        ORDER BY id ASC
    """, (conversation_id,))

    messages = cursor.fetchall()
    connection.close()

    history = []

    for message in messages:
        history.append({
            "role": message[0],
            "message": message[1],
            "created_at": message[2]
        })

    return history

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
    history = get_chat_history("CONV001")

    for message in history:
        print(message)