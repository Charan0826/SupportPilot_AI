
# Mock ShopEase order database

orders = {
    "ORD1001": {
        "customer": "Rahul",
        "product": "Wireless Headphones",
        "status": "Shipped",
        "delivery": "Expected in 2 days"
    },

    "ORD1002": {
        "customer": "Priya",
        "product": "Smart Watch",
        "status": "Processing",
        "delivery": "Not shipped yet"
    },

    "ORD1003": {
        "customer": "Arjun",
        "product": "Laptop Stand",
        "status": "Delivered",
        "delivery": "Delivered yesterday"
    }
}


def get_order(order_id: str):
    """Look up a ShopEase order using its order ID."""
    order = orders.get(order_id)
    if order is None:
        return {
        "found": False,
        "message": "No order found with this order ID."
    }

    return {
    "found": True,
    "order": order
    }


# Test the function
if __name__ == "__main__":
    result = get_order("ORD9999")

    if result["found"]:
        print("Order found!")
        print(result["order"])
    else:
        print("Order not found!")
        print(result["message"])
