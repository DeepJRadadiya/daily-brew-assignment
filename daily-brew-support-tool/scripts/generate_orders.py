
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path
from collections import Counter, defaultdict

# ==================================================
# CONFIGURATION
# ==================================================

TOTAL_ORDERS = 100000
TOTAL_CUSTOMERS = 1500

START_ORDER_ID = 10231
START_AWB_ID = 883201

RANDOM_SEED = 42

random.seed(RANDOM_SEED)

OUTPUT_FILE = Path(__file__).with_name("dataxl.csv")

# Order creation date range
START_DATE = datetime(2026, 10, 1, 8, 0, 0)
END_DATE = datetime(2026, 12, 5, 21, 59, 59)

# ==================================================
# CUSTOMER DATA
# ==================================================

FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Arjun", "Kabir",
    "Reyansh", "Ishaan", "Krishna", "Rohan", "Dev",
    "Diya", "Aanya", "Ananya", "Aadhya", "Ira",
    "Meera", "Kiara", "Riya", "Saanvi", "Myra",
    "Rahul", "Karan", "Amit", "Nikhil", "Varun",
    "Priya", "Neha", "Sneha", "Pooja", "Anjali",
    "Yash", "Dhruv", "Manav", "Parth", "Harsh",
    "Tanvi", "Kavya", "Nisha", "Simran", "Ritika",
    "Siddharth", "Akash", "Jay", "Om", "Krish",
    "Avni", "Shreya", "Ishita", "Tara", "Mira",
    "Rudra", "Atharv", "Vihaan", "Aarohi", "Navya",
    "Sakshi", "Mihir", "Devansh", "Aniket", "Rachit"
]

LAST_NAMES = [
    "Shah", "Patel", "Mehta", "Sharma", "Verma",
    "Gupta", "Desai", "Joshi", "Reddy", "Rao",
    "Kapoor", "Malhotra", "Singh", "Kumar", "Agarwal",
    "Chauhan", "Trivedi", "Pandya", "Mishra", "Jain",
    "Bhatia", "Soni", "Thakur", "Chopra", "Nair",
    "Iyer", "Menon", "Kulkarni", "Pillai", "Gandhi",
    "Parekh", "Dave", "Saxena", "Bose", "Banerjee",
    "Mukherjee", "Chatterjee", "Shetty", "Patil", "Das",
    "Roy", "Khan", "Ansari", "Purohit", "Modi",
    "Gohil", "Solanki", "Rana", "Rawat", "Yadav",
    "Tiwari", "Pandey", "Sinha", "Dutta", "Ghosh",
    "Bhatt", "Vyas", "Raval", "Kothari", "Seth"
]

PIN_CODES = [
    "380001", "380015", "380054", "400050", "400001",
    "560034", "560001", "110017", "110001", "411001",
    "500081", "600001", "302001", "395007", "395009",
    "122001", "700001", "226001", "390001", "452001"
]

# ==================================================
# PRODUCT CATALOGUE
# Prices taken from the supplied example records.
# ==================================================

PRODUCTS = {
    "Cold Brew 6-pack": 540,
    "Beans 250g": 399,
    "Instant Coffee": 249
}

# ==================================================
# ORDER STATUSES
# ==================================================

ORDER_STATUSES = [
    "processing",
    "packed",
    "shipped",
    "delivered",
    "returned",
    "cancelled"
]

STATUS_WEIGHTS = [10, 12, 18, 45, 8, 7]

# ==================================================
# HELPER FUNCTIONS
# ==================================================

def format_date(date):
    return date.strftime("%Y-%m-%dT%H:%M:%S")


def parse_date(date_string):
    return datetime.strptime(
        date_string,
        "%Y-%m-%dT%H:%M:%S"
    )


def random_shipping_date(created_at):
    return created_at + timedelta(
        days=random.randint(1, 4),
        hours=random.randint(1, 6)
    )


# ==================================================
# GENERATE UNIQUE CUSTOMERS
# ==================================================

def generate_customers():

    customers = []

    name_combinations = [
        f"{first} {last}"
        for first in FIRST_NAMES
        for last in LAST_NAMES
    ]

    random.shuffle(name_combinations)

    if TOTAL_CUSTOMERS > len(name_combinations):
        raise ValueError("Not enough unique name combinations.")

    for i in range(TOTAL_CUSTOMERS):

        customer = {
            "customer_phone": str(9000000000 + i),
            "customer_name": name_combinations[i],
            "pincode": random.choice(PIN_CODES)
        }

        customers.append(customer)

    return customers


# ==================================================
# GENERATE ORDER ITEMS
# ==================================================

def generate_items():

    product_names = random.sample(
        list(PRODUCTS.keys()),
        random.randint(1, 3)
    )

    items = []
    total = 0

    for product in product_names:

        quantity = random.randint(1, 3)
        price = PRODUCTS[product]

        total += price * quantity

        items.append(
            f"{product} x{quantity}"
        )

    return "; ".join(items), total


# ==================================================
# GENERATE CUSTOMER ORDER COUNTS
# Every customer gets at least one order.
# Remaining orders are distributed randomly.
# ==================================================

def generate_order_counts():

    counts = [1] * TOTAL_CUSTOMERS

    remaining = TOTAL_ORDERS - TOTAL_CUSTOMERS

    for _ in range(remaining):

        customer_index = random.randrange(TOTAL_CUSTOMERS)

        counts[customer_index] += 1

    return counts


# ==================================================
# GENERATE UNIQUE ORDER DATES PER CUSTOMER
#
# Each customer's order dates:
# - Are different.
# - Are chronological.
# - Stay within the configured date range.
# ==================================================

def generate_customer_dates(order_count):

    total_seconds = int(
        (END_DATE - START_DATE).total_seconds()
    )

    if order_count > total_seconds + 1:
        raise ValueError("Not enough unique timestamps.")

    offsets = random.sample(
        range(total_seconds + 1),
        order_count
    )

    offsets.sort()

    dates = [
        START_DATE + timedelta(seconds=offset)
        for offset in offsets
    ]

    return dates


# ==================================================
# GENERATE SINGLE ORDER
# ==================================================

def generate_order(order_number, customer, created_at):

    order_id = f"DB{START_ORDER_ID + order_number}"

    status = random.choices(
        ORDER_STATUSES,
        weights=STATUS_WEIGHTS,
        k=1
    )[0]

    items, total = generate_items()

    courier = ""
    awb = ""
    shipped_at = ""

    # Orders that have shipped must have tracking details.
    if status in ["shipped", "delivered", "returned"]:

        courier = random.choice([
            "Delhivery",
            "BlueDart"
        ])

        awb = f"DBAWB{START_AWB_ID + order_number}"

        shipping_date = random_shipping_date(created_at)

        shipped_at = format_date(shipping_date)

    return {
        "order_id": order_id,
        "customer_phone": customer["customer_phone"],
        "customer_name": customer["customer_name"],
        "created_at": format_date(created_at),
        "status": status,
        "courier": courier,
        "awb": awb,
        "pincode": customer["pincode"],
        "items": items,
        "total": total,
        "shipped_at": shipped_at
    }


# ==================================================
# VALIDATE GENERATED ORDERS
# ==================================================

def validate_orders(orders, customers):

    assert len(orders) == TOTAL_ORDERS

    # Unique order IDs
    order_ids = [
        order["order_id"] for order in orders
    ]

    assert len(order_ids) == len(set(order_ids))

    # Unique customer names and phone numbers
    names = [
        customer["customer_name"]
        for customer in customers
    ]

    phones = [
        customer["customer_phone"]
        for customer in customers
    ]

    assert len(names) == len(set(names))
    assert len(phones) == len(set(phones))

    # Verify customer details remain consistent.
    customer_details = {}

    # Track dates for every customer.
    customer_dates = defaultdict(list)

    # Track AWB numbers.
    awb_numbers = []

    for order in orders:

        phone = order["customer_phone"]

        details = (
            order["customer_name"],
            order["pincode"]
        )

        if phone in customer_details:
            assert customer_details[phone] == details
        else:
            customer_details[phone] = details

        created_at = parse_date(order["created_at"])

        customer_dates[phone].append(created_at)

        # Check order date range.
        assert START_DATE <= created_at <= END_DATE

        # Validate shipment details.
        if order["status"] in [
            "shipped",
            "delivered",
            "returned"
        ]:

            assert order["courier"]
            assert order["awb"]
            assert order["shipped_at"]

            shipping_date = parse_date(
                order["shipped_at"]
            )

            assert shipping_date > created_at

            awb_numbers.append(order["awb"])

        else:

            assert not order["courier"]
            assert not order["awb"]
            assert not order["shipped_at"]

        # Validate totals.
        assert isinstance(order["total"], int)
        assert order["total"] > 0

        # Validate pincode format.
        assert len(order["pincode"]) == 6
        assert order["pincode"].isdigit()

    # Every customer's order dates must be unique.
    for phone, dates in customer_dates.items():

        assert len(dates) == len(set(dates))

        # Every repeat order must be chronological.
        assert dates == sorted(dates)

    # AWB numbers must be unique.
    assert len(awb_numbers) == len(set(awb_numbers))

    # Every customer must have at least one order.
    assert len(customer_dates) == TOTAL_CUSTOMERS

    print("All validation checks passed!")


# ==================================================
# SAVE CSV
# ==================================================

def save_csv(orders):

    fieldnames = [
        "order_id",
        "customer_phone",
        "customer_name",
        "created_at",
        "status",
        "courier",
        "awb",
        "pincode",
        "items",
        "total",
        "shipped_at"
    ]

    with open(
        OUTPUT_FILE,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(orders)


# ==================================================
# MAIN FUNCTION
# ==================================================

def main():

    print("Generating Brew Buddy order dataset...")

    customers = generate_customers()

    order_counts = generate_order_counts()

    orders = []

    order_number = 0

    for customer_index, customer in enumerate(customers):

        customer_order_count = order_counts[customer_index]

        # Generate different chronological dates
        # for each customer's orders.
        customer_dates = generate_customer_dates(
            customer_order_count
        )

        for created_at in customer_dates:

            order = generate_order(
                order_number,
                customer,
                created_at
            )

            orders.append(order)

            order_number += 1

    # Validate before shuffling.
    validate_orders(orders, customers)

    # Shuffle rows for realistic dataset distribution.
    random.shuffle(orders)

    # Save CSV.
    save_csv(orders)

    # Calculate summary.
    status_counts = Counter(
        order["status"]
        for order in orders
    )

    print("\n================================")
    print("DATASET GENERATED SUCCESSFULLY")
    print("================================")

    print(f"Output file: {OUTPUT_FILE}")
    print(f"Total orders: {len(orders)}")
    print(f"Unique customers: {len(customers)}")
    print(f"Unique names: {len(set(c['customer_name'] for c in customers))}")
    print(f"Unique phone numbers: {len(set(c['customer_phone'] for c in customers))}")

    print("\nOrder status distribution:")

    for status in ORDER_STATUSES:
        print(f"{status}: {status_counts[status]}")

    print("\nCSV columns:")
    print("order_id, customer_phone, customer_name,")
    print("created_at, status, courier, awb, pincode,")
    print("items, total, shipped_at")

    print("\nValidation: PASSED")


if __name__ == "__main__":
    main()
