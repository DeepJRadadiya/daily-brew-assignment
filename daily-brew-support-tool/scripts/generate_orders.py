
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path
from collections import Counter, defaultdict

# ==================================================
# CONFIGURATION
# ==================================================

TOTAL_ORDERS = 100000
TOTAL_CUSTOMERS = 25000

START_ORDER_ID = 10231
START_AWB_ID = 883201

RANDOM_SEED = 42

random.seed(RANDOM_SEED)

OUTPUT_FILE = Path(__file__).with_name("dataxl.csv")

# Order creation date range
START_DATE = datetime(2026, 10, 1, 8, 0, 0)
END_DATE = datetime(2026, 12, 5, 21, 59, 59)
REFERENCE_DATE = datetime(2026, 12, 12)
LATE_SHIPMENT_DAYS = 7
LATE_SHIPMENT_RATIO = 0.05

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


def random_shipping_date(created_at, late=False):
    shipping_date = created_at + timedelta(
        days=random.randint(1, 4),
        hours=random.randint(1, 6)
    )

    latest_late_date = REFERENCE_DATE.date() - timedelta(
        days=LATE_SHIPMENT_DAYS + 1
    )
    if late or shipping_date.date() > latest_late_date:
        return shipping_date

    earliest_recent_date = REFERENCE_DATE.date() - timedelta(
        days=LATE_SHIPMENT_DAYS
    )
    earliest_recent = datetime.combine(
        earliest_recent_date,
        datetime.min.time()
    )
    latest_recent = datetime.combine(
        REFERENCE_DATE.date(),
        datetime.max.time()
    )
    recent_seconds = int((latest_recent - earliest_recent).total_seconds())
    return earliest_recent + timedelta(seconds=random.randint(0, recent_seconds))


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

    for i in range(TOTAL_CUSTOMERS):

        name = name_combinations[i % len(name_combinations)]
        if i >= len(name_combinations):
            name = f"{name} {i + 1:05d}"

        customer = {
            "customer_phone": str(9000000000 + i),
            "customer_name": name,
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
# Every customer gets between one and five orders.
# ==================================================

def generate_order_counts():

    counts = [1] * TOTAL_CUSTOMERS
    remaining = TOTAL_ORDERS - TOTAL_CUSTOMERS
    if remaining < 0 or TOTAL_ORDERS > TOTAL_CUSTOMERS * 5:
        raise ValueError("Order total must allow 1 to 5 orders per customer.")

    available_customers = list(range(TOTAL_CUSTOMERS))
    while remaining:
        available_index = random.randrange(len(available_customers))
        customer_index = available_customers[available_index]
        counts[customer_index] += 1
        remaining -= 1

        if counts[customer_index] == 5:
            available_customers[available_index] = available_customers[-1]
            available_customers.pop()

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

def generate_order(order_number, customer, created_at, status, late_shipment):

    order_id = f"DB{START_ORDER_ID + order_number}"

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

        shipping_date = random_shipping_date(
            created_at,
            late=late_shipment and status == "shipped"
        )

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
    customer_order_counts = Counter()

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
        customer_order_counts[phone] += 1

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
    assert all(1 <= count <= 5 for count in customer_order_counts.values())

    shipped_orders = [
        order for order in orders if order["status"] == "shipped"
    ]
    late_shipped_orders = [
        order
        for order in shipped_orders
        if (
            REFERENCE_DATE.date() - parse_date(order["shipped_at"]).date()
        ).days > LATE_SHIPMENT_DAYS
    ]
    expected_late_count = round(len(shipped_orders) * LATE_SHIPMENT_RATIO)
    assert len(late_shipped_orders) == expected_late_count

    print("All validation checks passed!")
    print(
        f"Orders per customer: {min(customer_order_counts.values())}"
        f"-{max(customer_order_counts.values())}"
    )
    print(
        f"Shipped orders older than {LATE_SHIPMENT_DAYS} days: "
        f"{len(late_shipped_orders)}/{len(shipped_orders)} "
        f"({len(late_shipped_orders) / len(shipped_orders):.2%})"
    )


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

    order_plans = []

    order_number = 0

    for customer_index, customer in enumerate(customers):

        customer_order_count = order_counts[customer_index]

        # Generate different chronological dates
        # for each customer's orders.
        customer_dates = generate_customer_dates(
            customer_order_count
        )

        for created_at in customer_dates:
            status = random.choices(
                ORDER_STATUSES,
                weights=STATUS_WEIGHTS,
                k=1
            )[0]
            order_plans.append(
                (customer, created_at, status)
            )
            order_number += 1

    shipped_indices = [
        index
        for index, (_, _, status) in enumerate(order_plans)
        if status == "shipped"
    ]
    late_count = round(len(shipped_indices) * LATE_SHIPMENT_RATIO)
    latest_late_date = REFERENCE_DATE.date() - timedelta(
        days=LATE_SHIPMENT_DAYS + 1
    )
    latest_late_created_at = (
        datetime.combine(latest_late_date, datetime.max.time())
        - timedelta(days=4, hours=6)
    )
    eligible_late_indices = [
        index
        for index in shipped_indices
        if order_plans[index][1] <= latest_late_created_at
    ]
    if len(eligible_late_indices) < late_count:
        raise ValueError("Not enough old shipped orders to meet the late target.")
    late_indices = set(random.sample(eligible_late_indices, late_count))

    orders = [
        generate_order(
            index,
            customer,
            created_at,
            status,
            index in late_indices
        )
        for index, (customer, created_at, status) in enumerate(order_plans)
    ]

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
