import uuid
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

# Set seed for reproducibility
np.random.seed(42)

# Configuration
NUM_SESSIONS = 25000
START_DATE = datetime(2026, 11, 1)
DAYS = 30

DEVICES = ["mobile", "desktop"]
DEVICE_PROBS = [0.65, 0.35]

SOURCES = ["organic", "paid_ad", "email", "social"]
SOURCE_PROBS = [0.35, 0.30, 0.15, 0.20]

CATEGORIES = {
    "Electronics": (49.99, 799.99),
    "Clothing": (19.99, 149.99),
    "Home & Kitchen": (24.99, 249.99),
    "Beauty": (9.99, 89.99),
    "Sports": (14.99, 299.99),
}
CATEGORY_NAMES = list(CATEGORIES.keys())

events = []

for i in range(NUM_SESSIONS):
    user_id = f"U{np.random.randint(1, 15000):05d}"
    session_id = f"S{i + 1:06d}"
    device = np.random.choice(DEVICES, p=DEVICE_PROBS)
    source = np.random.choice(SOURCES, p=SOURCE_PROBS)
    ab_group = np.random.choice(["control", "variant"])

    # Pick a random session start time over the 30-day window
    random_seconds = np.random.randint(0, DAYS * 86400)
    current_time = START_DATE + timedelta(seconds=int(random_seconds))

    # Pick a product category and price
    category = np.random.choice(CATEGORY_NAMES)
    low, high = CATEGORIES[category]
    price = round(float(np.random.uniform(low, high)), 2)
    product_id = f"P{np.random.randint(100, 999)}"

    def log_event(event_type, time_delta_sec):
        global current_time
        current_time += timedelta(seconds=int(time_delta_sec))
        events.append({
            "event_id": str(uuid.uuid4())[:12],
            "user_id": user_id,
            "session_id": session_id,
            "event_time": current_time.strftime("%Y-%m-%d %H:%M:%S"),
            "event_type": event_type,
            "product_id": product_id,
            "category": category,
            "price": price,
            "device": device,
            "traffic_source": source,
            "ab_group": ab_group,
        })

    # Stage 1: Everyone starts with a page_view
    log_event("page_view", 0)

    # Adjust funnel probabilities based on device & A/B group
    p_product = 0.72 if device == "desktop" else 0.62
    p_cart = 0.42 if device == "desktop" else 0.30
    p_checkout = 0.58 if device == "desktop" else 0.48
    # Variant checkout improves purchase conversion
    p_purchase = 0.62 if ab_group == "control" else 0.69

    # Stage 2: product_view
    if np.random.rand() < p_product:
        log_event("product_view", np.random.randint(10, 120))

        # Stage 3: add_to_cart
        if np.random.rand() < p_cart:
            log_event("add_to_cart", np.random.randint(15, 180))

            # Stage 4: begin_checkout
            if np.random.rand() < p_checkout:
                log_event("begin_checkout", np.random.randint(20, 240))

                # Stage 5: purchase
                if np.random.rand() < p_purchase:
                    log_event("purchase", np.random.randint(30, 300))

df = pd.DataFrame(events)
output_path = "data/events.csv"
df.to_csv(output_path, index=False)

print(f"Generated {len(df):,} events across {NUM_SESSIONS:,} sessions.")
print(f"Saved to {output_path}")
print("\nEvent counts by stage:")
print(df["event_type"].value_counts())