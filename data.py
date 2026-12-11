"""Project input data: 12 restaurants x 5 categories."""
CATEGORIES = ["Veg", "Non-Veg", "Dessert", "Fresh Juice", "Fast Food"]

POOL = {
    "Veg": [("Paneer Butter Masala", 220, 4.5), ("Veg Biryani", 180, 4.3), ("Dal Tadka", 140, 4.2),
            ("Mushroom Masala", 200, 4.1), ("Veg Pulao", 150, 4.0), ("Palak Paneer", 210, 4.4)],
    "Non-Veg": [("Chicken Biryani", 250, 4.7), ("Butter Chicken", 280, 4.6), ("Mutton Curry", 340, 4.5),
                ("Fish Fry", 260, 4.3), ("Chicken 65", 220, 4.4), ("Egg Curry", 160, 4.0)],
    "Dessert": [("Gulab Jamun", 80, 4.5), ("Chocolate Brownie", 120, 4.6), ("Ice Cream Sundae", 110, 4.4),
                ("Rasmalai", 100, 4.5), ("Cheesecake", 160, 4.7), ("Kulfi", 70, 4.2)],
    "Fresh Juice": [("Orange Juice", 70, 4.2), ("Watermelon Juice", 60, 4.3), ("Mango Juice", 80, 4.5),
                    ("Pineapple Juice", 75, 4.1), ("Pomegranate Juice", 95, 4.4), ("Sweet Lime Juice", 60, 4.0)],
    "Fast Food": [("Veg Burger", 99, 4.1), ("Cheese Pizza", 199, 4.4), ("French Fries", 89, 4.2),
                  ("Chicken Wrap", 149, 4.3), ("Veg Sandwich", 79, 4.0), ("Chicken Nuggets", 129, 4.2)],
}

RESTAURANTS = [
    ("Spice Garden", "Anna Nagar", ["Veg", "Dessert"]),
    ("Biryani Bhavan", "T Nagar", ["Non-Veg", "Fast Food"]),
    ("Green Leaf", "Adyar", ["Veg", "Fresh Juice"]),
    ("Sweet Tooth", "Velachery", ["Dessert", "Fresh Juice"]),
    ("Burger Barn", "Guindy", ["Fast Food", "Dessert"]),
    ("Royal Tandoor", "Anna Nagar", ["Non-Veg", "Veg"]),
    ("Juice Junction", "Tambaram", ["Fresh Juice", "Fast Food"]),
    ("Pizza Planet", "T Nagar", ["Fast Food", "Veg"]),
    ("Sea Breeze Grill", "Adyar", ["Non-Veg", "Fresh Juice"]),
    ("Dessert Dreams", "Guindy", ["Dessert", "Veg"]),
    ("Curry Leaf", "Velachery", ["Veg", "Non-Veg", "Dessert"]),
    ("Snack Shack", "Tambaram", ["Fast Food", "Fresh Juice", "Non-Veg"]),
]

AREA_EDGES = [("Anna Nagar", "T Nagar"), ("T Nagar", "Adyar"), ("Adyar", "Velachery"),
              ("Adyar", "Guindy"), ("Guindy", "Tambaram"), ("Velachery", "Tambaram")]


def build_menu():
    menu = []
    for i, (rest, area, cats) in enumerate(RESTAURANTS):
        for c in cats:
            for k in range(4):
                name, price, rating = POOL[c][(i + k) % 6]
                menu.append({"rest": rest, "area": area, "cat": c, "name": name,
                             "price": price + (i % 3) * 5, "rating": rating})
    return menu
