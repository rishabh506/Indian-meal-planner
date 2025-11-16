import pandas as pd
import json
import os
from datetime import datetime, timedelta
import numpy as np

# Create data directory if it doesn't exist
os.makedirs('data', exist_ok=True)

# Generate recipes data
recipes_data = []
recipe_templates = [
    ("Quick Oatmeal", True, 10, 2.50, 2),
    ("Scrambled Eggs", False, 15, 3.00, 2),
    ("Avocado Toast", True, 10, 4.00, 1),
    ("Chicken Salad", False, 20, 8.00, 2),
    ("Vegetable Soup", True, 30, 4.50, 4),
    ("Grilled Cheese", True, 15, 3.50, 1),
    ("Spaghetti Bolognese", False, 45, 10.00, 4),
    ("Caesar Salad", False, 15, 7.00, 2),
    ("Vegetable Stir Fry", True, 25, 6.00, 3),
    ("Beef Tacos", False, 35, 12.00, 4)
]

for i, (title, vegetarian, time_mins, avg_cost, servings) in enumerate(recipe_templates):
    ingredients = [
        {"name": f"ingredient_{i}_{j}", "amount": 100 + j*50, "unit": "g"}
        for j in range(3)
    ]
    
    recipes_data.append({
        'id': i + 1,
        'title': title,
        'ingredients_json': json.dumps(ingredients),
        'time_mins': time_mins,
        'servings': servings,
        'vegetarian': vegetarian,
        'avg_cost': avg_cost
    })

recipes_df = pd.DataFrame(recipes_data)
recipes_df.to_csv('data/recipes.csv', index=False)
print("✅ recipes.csv created successfully")

# Generate prices data
prices_data = []
items = [f"ingredient_{i}" for i in range(1, 31)]
stores = ['Walmart', 'Target', 'Kroger']

for item in items:
    for store in stores:
        prices_data.append({
            'item': item,
            'store': store,
            'price_per_unit': round(np.random.uniform(0.5, 10.0), 2),
            'unit': 'g'
        })

prices_df = pd.DataFrame(prices_data)
prices_df.to_csv('data/prices.csv', index=False)
print("✅ prices.csv created successfully")

# Generate pantry data
pantry_data = []
for i in range(1, 11):
    expiry_date = datetime.now() + timedelta(days=np.random.randint(1, 30))
    pantry_data.append({
        'item': f'ingredient_{i}',
        'amount': np.random.randint(50, 200),
        'unit': 'g',
        'expiry_date': expiry_date.strftime('%Y-%m-%d')
    })

pantry_df = pd.DataFrame(pantry_data)
pantry_df.to_csv('data/pantry.csv', index=False)
print("✅ pantry.csv created successfully")

print("\n🎉 All data files regenerated with proper formatting!")
