import pandas as pd
import json
import os
from datetime import datetime, timedelta
import numpy as np

# Create data directory if it doesn't exist
os.makedirs('data', exist_ok=True)

# Indian recipes data
recipes_data = []
indian_recipes = [
    ("Dal Tadka", True, 30, 120, 4, True),
    ("Chicken Biryani", False, 60, 350, 6, False),
    ("Palak Paneer", True, 45, 200, 4, True),
    ("Samosa", True, 40, 80, 8, True),
    ("Butter Chicken", False, 50, 280, 4, False),
    ("Masoor Dal", True, 25, 100, 4, True),
    ("Aloo Gobi", True, 35, 150, 4, True),
    ("Rogan Josh", False, 55, 320, 4, False),
    ("Chole Bhature", True, 45, 180, 4, True),
    ("Fish Curry", False, 40, 250, 4, False),
    ("Paneer Tikka", True, 35, 220, 4, True),
    ("Rajma", True, 40, 140, 4, True),
    ("Hyderabadi Chicken", False, 50, 300, 4, False),
    ("Baingan Bharta", True, 30, 110, 4, True),
    ("Mutton Curry", False, 60, 380, 4, False)
]

# Indian ingredients
indian_ingredients = [
    "rice", "dal", "onion", "tomato", "garlic", "ginger", "turmeric", "cumin", "coriander",
    "chili powder", "garam masala", "paneer", "chicken", "potato", "cauliflower", "spinach",
    "flour", "oil", "ghee", "mustard seeds", "curry leaves", "green chilies", "lemon", "yogurt",
    "coconut", "cashews", "almonds", "basmati rice", "mint", "cilantro"
]

for i, (title, vegetarian, time_mins, avg_cost_inr, servings, is_veg) in enumerate(indian_recipes):
    # Generate realistic ingredients for each recipe
    ingredients = []
    num_ingredients = np.random.randint(4, 8)
    selected_ingredients = np.random.choice(indian_ingredients, num_ingredients, replace=False)
    
    for ingredient in selected_ingredients:
        # Realistic amounts in Indian cooking units
        if ingredient in ["rice", "flour", "dal"]:
            amount = np.random.randint(200, 500)
            unit = "g"
        elif ingredient in ["oil", "ghee"]:
            amount = np.random.randint(2, 8)
            unit = "tbsp"
        elif ingredient in ["turmeric", "cumin", "coriander", "chili powder", "garam masala"]:
            amount = np.random.randint(1, 3)
            unit = "tsp"
        elif ingredient in ["onion", "tomato", "potato", "cauliflower", "spinach"]:
            amount = np.random.randint(2, 6)
            unit = "pieces"
        elif ingredient in ["garlic", "ginger"]:
            amount = np.random.randint(10, 30)
            unit = "g"
        elif ingredient in ["chicken", "paneer", "fish", "mutton"]:
            amount = np.random.randint(300, 600)
            unit = "g"
        else:
            amount = np.random.randint(50, 200)
            unit = "g"
        
        ingredients.append({
            "name": ingredient,
            "amount": amount,
            "unit": unit
        })
    
    recipes_data.append({
        'id': i + 1,
        'title': title,
        'ingredients_json': json.dumps(ingredients),
        'time_mins': time_mins,
        'servings': servings,
        'vegetarian': is_veg,
        'avg_cost': avg_cost_inr
    })

recipes_df = pd.DataFrame(recipes_data)
recipes_df.to_csv('data/recipes.csv', index=False)
print("✅ Indian recipes.csv created successfully")

# Generate prices data in INR
prices_data = []
stores = ['Big Bazaar', 'Reliance Fresh', 'D-Mart', 'Local Market', 'Spencer\'s']

for ingredient in indian_ingredients:
    for store in stores:
        # Realistic Indian prices in INR
        if ingredient in ["rice", "flour"]:
            price_per_unit = np.random.uniform(40, 80)
            unit = "kg"
        elif ingredient in ["dal"]:
            price_per_unit = np.random.uniform(80, 150)
            unit = "kg"
        elif ingredient in ["oil", "ghee"]:
            price_per_unit = np.random.uniform(120, 200)
            unit = "liter"
        elif ingredient in ["turmeric", "cumin", "coriander", "chili powder", "garam masala"]:
            price_per_unit = np.random.uniform(20, 60)
            unit = "100g"
        elif ingredient in ["onion", "tomato", "potato", "cauliflower"]:
            price_per_unit = np.random.uniform(20, 50)
            unit = "kg"
        elif ingredient in ["spinach"]:
            price_per_unit = np.random.uniform(15, 30)
            unit = "bunch"
        elif ingredient in ["chicken", "fish", "mutton"]:
            price_per_unit = np.random.uniform(200, 400)
            unit = "kg"
        elif ingredient in ["paneer"]:
            price_per_unit = np.random.uniform(250, 350)
            unit = "kg"
        elif ingredient in ["garlic", "ginger"]:
            price_per_unit = np.random.uniform(80, 120)
            unit = "kg"
        elif ingredient in ["lemon"]:
            price_per_unit = np.random.uniform(3, 8)
            unit = "piece"
        elif ingredient in ["yogurt"]:
            price_per_unit = np.random.uniform(40, 80)
            unit = "kg"
        elif ingredient in ["coconut"]:
            price_per_unit = np.random.uniform(25, 50)
            unit = "piece"
        elif ingredient in ["cashews", "almonds"]:
            price_per_unit = np.random.uniform(600, 900)
            unit = "kg"
        elif ingredient in ["basmati rice"]:
            price_per_unit = np.random.uniform(120, 200)
            unit = "kg"
        elif ingredient in ["mint", "cilantro"]:
            price_per_unit = np.random.uniform(10, 20)
            unit = "bunch"
        else:
            price_per_unit = np.random.uniform(30, 100)
            unit = "kg"
        
        prices_data.append({
            'item': ingredient,
            'store': store,
            'price_per_unit': round(price_per_unit, 2),
            'unit': unit
        })

prices_df = pd.DataFrame(prices_data)
prices_df.to_csv('data/prices.csv', index=False)
print("✅ Indian prices.csv created successfully")

# Generate pantry data with Indian ingredients
pantry_data = []
for i, ingredient in enumerate(indian_ingredients[:15]):  # First 15 ingredients in pantry
    expiry_date = datetime.now() + timedelta(days=np.random.randint(1, 30))
    
    # Realistic pantry amounts
    if ingredient in ["rice", "flour", "dal"]:
        amount = np.random.randint(1, 5)
        unit = "kg"
    elif ingredient in ["oil", "ghee"]:
        amount = np.random.randint(500, 2000)
        unit = "ml"
    elif ingredient in ["turmeric", "cumin", "coriander", "chili powder", "garam masala"]:
        amount = np.random.randint(100, 500)
        unit = "g"
    elif ingredient in ["onion", "tomato", "potato"]:
        amount = np.random.randint(5, 15)
        unit = "pieces"
    else:
        amount = np.random.randint(200, 800)
        unit = "g"
    
    pantry_data.append({
        'item': ingredient,
        'amount': amount,
        'unit': unit,
        'expiry_date': expiry_date.strftime('%Y-%m-%d')
    })

pantry_df = pd.DataFrame(pantry_data)
pantry_df.to_csv('data/pantry.csv', index=False)
print("✅ Indian pantry.csv created successfully")

print("\n🇮🇳 Indian meal planning data generated successfully!")
print(f"📊 {len(recipes_data)} Indian recipes")
print(f"💰 Prices in INR from {len(stores)} Indian stores")
print(f"🥫 {len(pantry_data)} pantry items with Indian ingredients")
