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

if __name__ == "__main__":
    print(get_ticket("SUP0001"))
    print(get_ticket("SUP0002"))