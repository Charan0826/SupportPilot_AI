
try:
    from .database import get_order
except ImportError:
    from database import get_order


# Test the function
if __name__ == "__main__":
    result = get_order("ORD1002")

    if result["found"]:
        print("Order found!")
        print(result["order"])
    else:
        print("Order not found!")
        print(result["message"])
