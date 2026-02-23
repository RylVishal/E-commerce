import json
from datetime import datetime

real_data = {
    "Garments": ["T-Shirt","Jeans","Scarf","Jacket","Hoodie",
                 "Kurta","Shirt","Blazer","Sweater","Shorts",
                 "Tracksuit","Skirt","Top","Coat","Dress"],

    "Electronics": ["Laptop","Headphones","Smart TV","Camera",
                    "Bluetooth Speaker","Tablet","Router",
                    "Keyboard","Mouse","Monitor",
                    "Power Bank","Charger","Drone",
                    "Gaming Console","Smartwatch"],

    "Footwear": ["Running Shoes","Sandals","Formal Shoes",
                 "Sneakers","Boots","Flip Flops",
                 "Loafers","Heels","Slippers",
                 "Clogs","Sports Shoes",
                 "Leather Shoes","Canvas Shoes",
                 "Ankle Boots","Skate Shoes"],

    "Watches": ["Digital Watch","Analog Watch","Smart Watch",
                "Sports Watch","Luxury Watch",
                "Leather Strap Watch","Metal Watch",
                "Fitness Watch","Chronograph",
                "Waterproof Watch","Kids Watch",
                "Classic Watch","Couple Watch",
                "Solar Watch","Designer Watch"],

    "Books": ["Python Book","Django Guide","React Handbook",
              "Data Structures","Algorithms",
              "Machine Learning","AI Basics",
              "Web Development","Database Design",
              "Operating Systems","Networking",
              "Cloud Computing","Cyber Security",
              "DevOps Guide","System Design"]
}

data = []
pk_counter = 1
category_id = 1

for category_name, products in real_data.items():

    # Add category
    data.append({
        "model": "products.category",
        "pk": category_id,
        "fields": {"name": category_name}
    })

    # Add products
    for product_name in products:
        data.append({
            "model": "products.product",
            "pk": pk_counter,
            "fields": {
                "p_name": product_name,
                "category": category_id,
                "desc": f"{product_name} high quality product",
                "price": "999.00",
                "date": datetime.utcnow().isoformat() + "Z"
            }
        })
        pk_counter += 1

    category_id += 1

with open("products/fixtures/products.json", "w") as f:
    json.dump(data, f, indent=2)

print("Realistic JSON created!")
