import pandas as pd
import json
from typing import Dict, List, Any
from datetime import datetime, timedelta

def load_recipes(file_path: str) -> pd.DataFrame:
    """Load recipes from CSV file."""
    try:
        df = pd.read_csv(file_path)
        # Parse ingredients JSON safely
        if 'ingredients_json' in df.columns:
            df['ingredients'] = df['ingredients_json'].apply(lambda x: json.loads(x) if pd.notna(x) else [])
        else:
            df['ingredients'] = []
        return df
    except Exception as e:
        print(f"Error loading recipes: {e}")
        # Return empty DataFrame with expected columns
        return pd.DataFrame(columns=['id', 'title', 'ingredients_json', 'ingredients', 'time_mins', 'servings', 'vegetarian', 'avg_cost'])

def load_prices(file_path: str) -> pd.DataFrame:
    """Load price data from CSV file."""
    try:
        df = pd.read_csv(file_path)
        return df
    except Exception as e:
        print(f"Error loading prices: {e}")
        return pd.DataFrame(columns=['item', 'store', 'price_per_unit', 'unit'])

def load_pantry(file_path: str) -> pd.DataFrame:
    """Load pantry data from CSV file."""
    try:
        df = pd.read_csv(file_path)
        if 'expiry_date' in df.columns:
            df['expiry_date'] = pd.to_datetime(df['expiry_date'])
        return df
    except Exception as e:
        print(f"Error loading pantry: {e}")
        return pd.DataFrame(columns=['item', 'amount', 'unit', 'expiry_date'])

def calculate_recipe_cost(recipe_ingredients: List[Dict], prices_df: pd.DataFrame) -> float:
    """Calculate the total cost of a recipe based on current prices."""
    total_cost = 0.0
    
    for ingredient in recipe_ingredients:
        item_name = ingredient['name'].lower()
        amount_needed = ingredient['amount']
        unit_needed = ingredient['unit']
        
        # Find best price for this ingredient
        matching_prices = prices_df[prices_df['item'].str.lower() == item_name]
        
        if not matching_prices.empty:
            # Get the cheapest price
            best_price = matching_prices.loc[matching_prices['price_per_unit'].idxmin()]
            price_per_unit = best_price['price_per_unit']
            price_unit = best_price['unit']
            
            # Convert units if needed (simplified conversion)
            if unit_needed == 'g' and price_unit == 'kg':
                unit_factor = 0.001
            elif unit_needed == 'kg' and price_unit == 'g':
                unit_factor = 1000
            elif unit_needed == 'ml' and price_unit == 'l':
                unit_factor = 0.001
            elif unit_needed == 'l' and price_unit == 'ml':
                unit_factor = 1000
            elif unit_needed == 'pieces' and 'piece' in price_unit:
                unit_factor = 1.0
            else:
                unit_factor = 1.0
            
            ingredient_cost = (amount_needed * unit_factor) * price_per_unit
            total_cost += ingredient_cost
    
    return total_cost

def check_pantry_availability(recipe_ingredients: List[Dict], pantry_df: pd.DataFrame) -> Dict[str, float]:
    """Check what ingredients are available in pantry and return missing items with quantities."""
    missing_items = {}
    
    for ingredient in recipe_ingredients:
        item_name = ingredient['name'].lower()
        amount_needed = ingredient['amount']
        unit_needed = ingredient['unit']
        
        # Check if item exists in pantry
        pantry_item = pantry_df[pantry_df['item'].str.lower() == item_name]
        
        if pantry_item.empty:
            missing_items[item_name] = amount_needed
        else:
            available_amount = pantry_item.iloc[0]['amount']
            if available_amount < amount_needed:
                missing_items[item_name] = amount_needed - available_amount
    
    return missing_items

def filter_recipes_by_preferences(recipes_df: pd.DataFrame, vegetarian: bool = None, 
                                 max_time: int = None, max_cost: float = None) -> pd.DataFrame:
    """Filter recipes based on user preferences."""
    filtered_df = recipes_df.copy()
    
    if vegetarian is not None:
        filtered_df = filtered_df[filtered_df['vegetarian'] == vegetarian]
    
    if max_time is not None:
        filtered_df = filtered_df[filtered_df['time_mins'] <= max_time]
    
    if max_cost is not None:
        filtered_df = filtered_df[filtered_df['avg_cost'] <= max_cost]
    
    return filtered_df

def generate_shopping_list(missing_items: Dict[str, float], prices_df: pd.DataFrame) -> pd.DataFrame:
    """Generate optimized shopping list with store recommendations."""
    shopping_list = []
    
    for item, amount in missing_items.items():
        # Find best price for this item
        matching_prices = prices_df[prices_df['item'].str.lower() == item.lower()]
        
        if not matching_prices.empty:
            best_price = matching_prices.loc[matching_prices['price_per_unit'].idxmin()]
            shopping_list.append({
                'item': item,
                'amount_needed': amount,
                'unit': best_price['unit'],
                'recommended_store': best_price['store'],
                'estimated_cost': amount * best_price['price_per_unit']
            })
        else:
            shopping_list.append({
                'item': item,
                'amount_needed': amount,
                'unit': 'unknown',
                'recommended_store': 'unknown',
                'estimated_cost': 0.0
            })
    
    return pd.DataFrame(shopping_list)

def get_nutritional_info(recipe_ingredients: List[Dict]) -> Dict[str, float]:
    """Estimate nutritional information (simplified)."""
    # This is a simplified nutritional estimation
    nutrition = {
        'calories': 0,
        'protein': 0,
        'carbs': 0,
        'fat': 0
    }
    
    # Basic nutritional values per 100g (simplified)
    nutrition_db = {
        'chicken': {'calories': 165, 'protein': 31, 'carbs': 0, 'fat': 3.6},
        'beef': {'calories': 250, 'protein': 26, 'carbs': 0, 'fat': 15},
        'salmon': {'calories': 208, 'protein': 20, 'carbs': 0, 'fat': 13},
        'rice': {'calories': 130, 'protein': 2.7, 'carbs': 28, 'fat': 0.3},
        'pasta': {'calories': 131, 'protein': 5, 'carbs': 25, 'fat': 1.1},
        'vegetables': {'calories': 25, 'protein': 2, 'carbs': 5, 'fat': 0.2},
        'cheese': {'calories': 402, 'protein': 25, 'carbs': 1.3, 'fat': 33},
        'eggs': {'calories': 155, 'protein': 13, 'carbs': 1.1, 'fat': 11}
    }
    
    for ingredient in recipe_ingredients:
        item_name = ingredient['name'].lower()
        amount = ingredient['amount']
        
        # Categorize ingredient
        category = None
        if any(key in item_name for key in ['chicken', 'beef', 'salmon']):
            category = item_name
        elif 'rice' in item_name:
            category = 'rice'
        elif 'pasta' in item_name or 'spaghetti' in item_name:
            category = 'pasta'
        elif any(veg in item_name for veg in ['broccoli', 'carrots', 'peppers', 'lettuce', 'tomatoes', 'onions', 'garlic']):
            category = 'vegetables'
        elif 'cheese' in item_name or 'parmesan' in item_name or 'mozzarella' in item_name:
            category = 'cheese'
        elif 'eggs' in item_name:
            category = 'eggs'
        
        if category and category in nutrition_db:
            factor = amount / 100  # Convert to per 100g basis
            for nutrient, value in nutrition_db[category].items():
                nutrition[nutrient] += value * factor
    
    return nutrition
