#!/usr/bin/env python3
"""
Enhanced Capstone Project - Personal Meal Planning Agents
MVP with Coordinator, Persistence, and Observability
"""

import sqlite3
import logging
import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from concurrent.futures import ThreadPoolExecutor, as_completed
import pandas as pd
import numpy as np

# Configure logging
os.makedirs('logs', exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class DatabaseManager:
    """Handles persistence with SQLite database"""
    
    def __init__(self, db_path: str = "app.db"):
        self.db_path = db_path
        self.init_database()
        logger.info(f"Database initialized at {db_path}")
    
    def init_database(self):
        """Initialize database tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                dietary_preference TEXT,
                budget REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Meal plans table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS meal_plans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                plan_data TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Shopping lists table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS shopping_lists (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                plan_id INTEGER,
                list_data TEXT,
                total_cost REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id),
                FOREIGN KEY (plan_id) REFERENCES meal_plans (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def save_user(self, name: str, dietary_preference: str = None, budget: float = None) -> int:
        """Save user to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (name, dietary_preference, budget) VALUES (?, ?, ?)",
            (name, dietary_preference, budget)
        )
        user_id = cursor.lastrowid
        conn.commit()
        conn.close()
        logger.info(f"User {name} saved with ID {user_id}")
        return user_id
    
    def save_meal_plan(self, user_id: int, plan_data: Dict) -> int:
        """Save meal plan to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Convert numpy types to Python types for JSON serialization
        def convert_numpy_types(obj):
            if isinstance(obj, dict):
                return {k: convert_numpy_types(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_numpy_types(item) for item in obj]
            elif hasattr(obj, 'item'):  # numpy scalar
                return obj.item()
            elif isinstance(obj, (np.int64, np.int32)):
                return int(obj)
            elif isinstance(obj, (np.float64, np.float32)):
                return float(obj)
            elif isinstance(obj, np.bool_):
                return bool(obj)
            else:
                return obj
        
        serializable_data = convert_numpy_types(plan_data)
        
        cursor.execute(
            "INSERT INTO meal_plans (user_id, plan_data) VALUES (?, ?)",
            (user_id, json.dumps(serializable_data))
        )
        plan_id = cursor.lastrowid
        conn.commit()
        conn.close()
        logger.info(f"Meal plan saved with ID {plan_id}")
        return plan_id
    
    def save_shopping_list(self, user_id: int, plan_id: int, list_data: Dict, total_cost: float) -> int:
        """Save shopping list to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Convert numpy types to Python types for JSON serialization
        def convert_numpy_types(obj):
            if isinstance(obj, dict):
                return {k: convert_numpy_types(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_numpy_types(item) for item in obj]
            elif hasattr(obj, 'item'):  # numpy scalar
                return obj.item()
            elif isinstance(obj, (np.int64, np.int32)):
                return int(obj)
            elif isinstance(obj, (np.float64, np.float32)):
                return float(obj)
            elif isinstance(obj, np.bool_):
                return bool(obj)
            else:
                return obj
        
        serializable_data = convert_numpy_types(list_data)
        
        cursor.execute(
            "INSERT INTO shopping_lists (user_id, plan_id, list_data, total_cost) VALUES (?, ?, ?, ?)",
            (user_id, plan_id, json.dumps(serializable_data), float(total_cost))
        )
        list_id = cursor.lastrowid
        conn.commit()
        conn.close()
        logger.info(f"Shopping list saved with ID {list_id}")
        return list_id
    
    def get_user_plans(self, user_id: int) -> List[Dict]:
        """Get all meal plans for a user"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT plan_data, created_at FROM meal_plans WHERE user_id = ? ORDER BY created_at DESC",
            (user_id,)
        )
        plans = []
        for row in cursor.fetchall():
            plans.append({
                'plan_data': json.loads(row[0]),
                'created_at': row[1]
            })
        conn.close()
        return plans

class MealPlannerAgent:
    """Creates 7-day meal schedules with breakfast, lunch, and dinner"""
    
    def __init__(self, recipes_df: pd.DataFrame):
        self.recipes_df = recipes_df
        self.meal_types = ['breakfast', 'lunch', 'dinner']
        logger.info("MealPlannerAgent initialized")
    
    def generate_weekly_schedule(self, dietary_constraint: str = None, budget_per_meal: float = None) -> Dict:
        """Generate 7-day meal plan with breakfast, lunch, dinner"""
        logger.info(f"Generating weekly schedule with dietary_constraint: {dietary_constraint}")
        
        # Filter recipes based on constraints
        filtered_recipes = self.recipes_df.copy()
        
        if dietary_constraint == 'vegetarian':
            filtered_recipes = filtered_recipes[filtered_recipes['vegetarian'] == True]
        elif dietary_constraint == 'non-vegetarian':
            filtered_recipes = filtered_recipes[filtered_recipes['vegetarian'] == False]
        
        if budget_per_meal:
            filtered_recipes = filtered_recipes[filtered_recipes['avg_cost'] <= budget_per_meal]
        
        # Ensure we have enough recipes
        if len(filtered_recipes) < 21:  # 7 days * 3 meals
            logger.warning(f"Not enough recipes ({len(filtered_recipes)}) for full weekly plan")
            filtered_recipes = self.recipes_df.copy()
        
        weekly_plan = {}
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        
        for day in days:
            daily_meals = {}
            for meal_type in self.meal_types:
                # Select recipe for this meal
                available_recipes = filtered_recipes.copy()
                
                # Add variety by avoiding repeats within the day
                used_recipes = [daily_meals[m]['id'] for m in daily_meals if 'id' in daily_meals[m]]
                if used_recipes:
                    available_recipes = available_recipes[~available_recipes['id'].isin(used_recipes)]
                
                if not available_recipes.empty:
                    # Weight selection based on meal type
                    if meal_type == 'breakfast':
                        # Prefer quicker meals for breakfast
                        weights = 1 / (available_recipes['time_mins'] + 1)
                    elif meal_type == 'lunch':
                        # Moderate time for lunch
                        weights = np.ones(len(available_recipes))
                    else:  # dinner
                        # More flexible for dinner
                        weights = np.ones(len(available_recipes))
                    
                    weights = weights / weights.sum()
                    selected_recipe = available_recipes.sample(1, weights=weights).iloc[0]
                    
                    daily_meals[meal_type] = {
                        'id': selected_recipe['id'],
                        'title': selected_recipe['title'],
                        'time_mins': selected_recipe['time_mins'],
                        'cost': selected_recipe['avg_cost'],
                        'vegetarian': selected_recipe['vegetarian'],
                        'servings': selected_recipe['servings'],
                        'ingredients': selected_recipe['ingredients']
                    }
                else:
                    # Fallback to any recipe
                    fallback = self.recipes_df.sample(1).iloc[0]
                    daily_meals[meal_type] = {
                        'id': fallback['id'],
                        'title': fallback['title'],
                        'time_mins': fallback['time_mins'],
                        'cost': fallback['avg_cost'],
                        'vegetarian': fallback['vegetarian'],
                        'servings': fallback['servings'],
                        'ingredients': fallback['ingredients']
                    }
            
            weekly_plan[day] = daily_meals
        
        logger.info("Weekly schedule generated successfully")
        return weekly_plan
    
    def calculate_nutrition_summary(self, weekly_plan: Dict) -> Dict:
        """Calculate nutritional summary for the weekly plan"""
        logger.info("Calculating nutrition summary")
        
        total_nutrition = {
            'calories': 0,
            'protein': 0,
            'carbs': 0,
            'fat': 0
        }
        
        meal_count = 0
        
        for day, daily_meals in weekly_plan.items():
            for meal_type, meal_data in daily_meals.items():
                meal_count += 1
                # Simplified nutrition calculation
                ingredients = meal_data.get('ingredients', [])
                
                for ingredient in ingredients:
                    # Basic nutritional estimation (simplified)
                    item_name = ingredient['name'].lower()
                    amount = ingredient['amount']
                    
                    # Very basic nutrition database (simplified)
                    if 'chicken' in item_name or 'beef' in item_name or 'salmon' in item_name:
                        total_nutrition['protein'] += amount * 0.2  # 20g protein per 100g
                        total_nutrition['calories'] += amount * 2.0  # 200 cal per 100g
                    elif 'rice' in item_name or 'pasta' in item_name or 'spaghetti' in item_name:
                        total_nutrition['carbs'] += amount * 0.25  # 25g carbs per 100g
                        total_nutrition['calories'] += amount * 1.3  # 130 cal per 100g
                    elif 'vegetable' in item_name or any(veg in item_name for veg in ['broccoli', 'carrot', 'pepper']):
                        total_nutrition['carbs'] += amount * 0.05  # 5g carbs per 100g
                        total_nutrition['calories'] += amount * 0.25  # 25 cal per 100g
        
        # Average per meal
        if meal_count > 0:
            avg_nutrition = {k: v/meal_count for k, v in total_nutrition.items()}
        else:
            avg_nutrition = total_nutrition
        
        return {
            'total_weekly': total_nutrition,
            'average_per_meal': avg_nutrition,
            'total_meals': meal_count
        }

class ShoppingAgent:
    """Aggregates ingredients, subtracts pantry, finds optimal prices"""
    
    def __init__(self, prices_df: pd.DataFrame, pantry_df: pd.DataFrame):
        self.prices_df = prices_df
        self.pantry_df = pantry_df
        logger.info("ShoppingAgent initialized")
    
    def aggregate_ingredients(self, weekly_plan: Dict) -> Dict[str, float]:
        """Aggregate all ingredients from weekly plan"""
        logger.info("Aggregating ingredients from weekly plan")
        
        ingredient_totals = {}
        
        for day, daily_meals in weekly_plan.items():
            for meal_type, meal_data in daily_meals.items():
                ingredients = meal_data.get('ingredients', [])
                
                for ingredient in ingredients:
                    item_name = ingredient['name'].lower()
                    amount = ingredient['amount']
                    unit = ingredient['unit']
                    
                    # Normalize to base units (simplified)
                    if unit == 'kg':
                        amount = amount * 1000  # convert to grams
                        unit = 'g'
                    elif unit == 'l':
                        amount = amount * 1000  # convert to ml
                        unit = 'ml'
                    
                    key = f"{item_name}_{unit}"
                    ingredient_totals[key] = ingredient_totals.get(key, 0) + amount
        
        logger.info(f"Aggregated {len(ingredient_totals)} unique ingredients")
        return ingredient_totals
    
    def subtract_pantry_items(self, ingredient_totals: Dict[str, float]) -> Dict[str, float]:
        """Subtract available pantry items from ingredient requirements"""
        logger.info("Subtracting pantry items")
        
        shopping_list = ingredient_totals.copy()
        
        for _, pantry_item in self.pantry_df.iterrows():
            pantry_name = pantry_item['item'].lower()
            pantry_amount = pantry_item['amount']
            pantry_unit = pantry_item['unit']
            
            # Find matching ingredients
            matching_keys = [k for k in shopping_list.keys() if pantry_name in k]
            
            for key in matching_keys:
                if shopping_list[key] > 0:
                    shopping_list[key] = max(0, shopping_list[key] - pantry_amount)
                    if shopping_list[key] == 0:
                        del shopping_list[key]
        
        logger.info(f"Pantry items subtracted. {len(shopping_list)} items remaining to buy")
        return shopping_list
    
    def find_optimal_prices(self, shopping_list: Dict[str, float]) -> Tuple[Dict, float]:
        """Find cheapest prices for shopping list items"""
        logger.info("Finding optimal prices")
        
        optimized_list = {}
        total_cost = 0.0
        
        for item_key, amount_needed in shopping_list.items():
            item_name = item_key.split('_')[0]
            
            # Find best price for this item
            matching_prices = self.prices_df[self.prices_df['item'].str.lower() == item_name]
            
            if not matching_prices.empty:
                # Get cheapest option
                best_price = matching_prices.loc[matching_prices['price_per_unit'].idxmin()]
                
                unit_price = best_price['price_per_unit']
                store = best_price['store']
                price_unit = best_price['unit']
                
                # Calculate cost (simplified unit conversion)
                if 'kg' in price_unit and 'g' in item_key:
                    unit_price = unit_price / 1000
                elif 'l' in price_unit and 'ml' in item_key:
                    unit_price = unit_price / 1000
                
                item_cost = amount_needed * unit_price
                total_cost += item_cost
                
                optimized_list[item_key] = {
                    'amount_needed': amount_needed,
                    'unit_price': unit_price,
                    'store': store,
                    'total_cost': item_cost
                }
            else:
                # Item not found in price database
                optimized_list[item_key] = {
                    'amount_needed': amount_needed,
                    'unit_price': 0.0,
                    'store': 'Unknown',
                    'total_cost': 0.0
                }
        
        logger.info(f"Optimal prices found. Total cost: ₹{total_cost:.2f}")
        return optimized_list, total_cost

class Coordinator:
    """Coordinates sequential and parallel agent execution"""
    
    def __init__(self, recipes_df: pd.DataFrame, prices_df: pd.DataFrame, pantry_df: pd.DataFrame):
        self.meal_planner = MealPlannerAgent(recipes_df)
        self.shopping_agent = ShoppingAgent(prices_df, pantry_df)
        self.db_manager = DatabaseManager()
        logger.info("Coordinator initialized")
    
    def run_sequential_workflow(self, user_name: str, dietary_constraint: str = None, budget_per_meal: float = None) -> Dict:
        """Run meal planning → shopping sequentially"""
        logger.info(f"Starting sequential workflow for user: {user_name}")
        
        # Save user
        user_id = self.db_manager.save_user(user_name, dietary_constraint, budget_per_meal)
        
        # Step 1: Meal Planning
        weekly_plan = self.meal_planner.generate_weekly_schedule(dietary_constraint, budget_per_meal)
        plan_id = self.db_manager.save_meal_plan(user_id, weekly_plan)
        
        # Step 2: Shopping
        ingredient_totals = self.shopping_agent.aggregate_ingredients(weekly_plan)
        shopping_list_raw = self.shopping_agent.subtract_pantry_items(ingredient_totals)
        optimized_shopping_list, total_cost = self.shopping_agent.find_optimal_prices(shopping_list_raw)
        
        # Save shopping list
        list_id = self.db_manager.save_shopping_list(user_id, plan_id, optimized_shopping_list, total_cost)
        
        result = {
            'user_id': user_id,
            'plan_id': plan_id,
            'list_id': list_id,
            'weekly_plan': weekly_plan,
            'shopping_list': optimized_shopping_list,
            'total_cost': total_cost,
            'workflow_type': 'sequential'
        }
        
        logger.info(f"Sequential workflow completed for user {user_name}")
        return result
    
    def run_parallel_workflow(self, user_name: str, dietary_constraint: str = None, budget_per_meal: float = None) -> Dict:
        """Run meal planning with parallel cost estimation and nutrition calculation"""
        logger.info(f"Starting parallel workflow for user: {user_name}")
        
        # Save user
        user_id = self.db_manager.save_user(user_name, dietary_constraint, budget_per_meal)
        
        # Start meal planning
        weekly_plan = self.meal_planner.generate_weekly_schedule(dietary_constraint, budget_per_meal)
        plan_id = self.db_manager.save_meal_plan(user_id, weekly_plan)
        
        # Run shopping and nutrition in parallel
        with ThreadPoolExecutor(max_workers=2) as executor:
            # Submit shopping task
            shopping_future = executor.submit(self._run_shopping_workflow, weekly_plan)
            
            # Submit nutrition task
            nutrition_future = executor.submit(self.meal_planner.calculate_nutrition_summary, weekly_plan)
            
            # Get results
            shopping_result = shopping_future.result()
            nutrition_result = nutrition_future.result()
        
        # Save shopping list
        list_id = self.db_manager.save_shopping_list(
            user_id, plan_id, shopping_result['optimized_list'], shopping_result['total_cost']
        )
        
        result = {
            'user_id': user_id,
            'plan_id': plan_id,
            'list_id': list_id,
            'weekly_plan': weekly_plan,
            'shopping_list': shopping_result['optimized_list'],
            'total_cost': shopping_result['total_cost'],
            'nutrition_summary': nutrition_result,
            'workflow_type': 'parallel'
        }
        
        logger.info(f"Parallel workflow completed for user {user_name}")
        return result
    
    def _run_shopping_workflow(self, weekly_plan: Dict) -> Dict:
        """Helper method for shopping workflow"""
        ingredient_totals = self.shopping_agent.aggregate_ingredients(weekly_plan)
        shopping_list_raw = self.shopping_agent.subtract_pantry_items(ingredient_totals)
        optimized_shopping_list, total_cost = self.shopping_agent.find_optimal_prices(shopping_list_raw)
        
        return {
            'optimized_list': optimized_shopping_list,
            'total_cost': total_cost
        }

def generate_mock_data():
    """Generate mock datasets if none exist"""
    logger.info("Generating mock datasets")
    
    # Mock recipes
    recipes = []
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
        
        recipes.append({
            'id': i + 1,
            'title': title,
            'ingredients_json': json.dumps(ingredients),
            'ingredients': ingredients,
            'time_mins': time_mins,
            'servings': servings,
            'vegetarian': vegetarian,
            'avg_cost': avg_cost
        })
    
    recipes_df = pd.DataFrame(recipes)
    
    # Mock prices
    prices = []
    for i in range(1, 31):
        prices.append({
            'item': f'ingredient_{i}',
            'store': np.random.choice(['Walmart', 'Target', 'Kroger']),
            'price_per_unit': round(np.random.uniform(0.5, 10.0), 2),
            'unit': 'g'
        })
    
    prices_df = pd.DataFrame(prices)
    
    # Mock pantry
    pantry = []
    for i in range(1, 11):
        expiry_date = datetime.now() + timedelta(days=np.random.randint(1, 30))
        pantry.append({
            'item': f'ingredient_{i}',
            'amount': np.random.randint(50, 200),
            'unit': 'g',
            'expiry_date': expiry_date.strftime('%Y-%m-%d')
        })
    
    pantry_df = pd.DataFrame(pantry)
    
    # Save mock data
    os.makedirs('data', exist_ok=True)
    recipes_df.to_csv('data/recipes.csv', index=False)
    prices_df.to_csv('data/prices.csv', index=False)
    pantry_df.to_csv('data/pantry.csv', index=False)
    
    logger.info("Mock datasets generated and saved")
    return recipes_df, prices_df, pantry_df

def main():
    """Main execution function"""
    logger.info("Starting Capstone Project - Personal Meal Planning Agents")
    
    # Check if data exists, generate if not
    try:
        recipes_df = pd.read_csv('data/recipes.csv')
        prices_df = pd.read_csv('data/prices.csv')
        pantry_df = pd.read_csv('data/pantry.csv')
        
        # Parse ingredients JSON
        recipes_df['ingredients'] = recipes_df['ingredients_json'].apply(json.loads)
        
        logger.info("Existing data loaded successfully")
    except FileNotFoundError:
        logger.info("No existing data found, generating mock datasets")
        recipes_df, prices_df, pantry_df = generate_mock_data()
    
    # Initialize coordinator
    coordinator = Coordinator(recipes_df, prices_df, pantry_df)
    
    # Demo sequential workflow
    print("\n" + "="*60)
    print("DEMO: Sequential Workflow")
    print("="*60)
    
    sequential_result = coordinator.run_sequential_workflow(
        user_name="Alice",
        dietary_constraint="vegetarian",
        budget_per_meal=8.0
    )
    
    print(f"✅ Sequential workflow completed!")
    print(f"   User ID: {sequential_result['user_id']}")
    print(f"   Total Cost: ₹{sequential_result['total_cost']:.2f}")
    print(f"   Meals planned: {len(sequential_result['weekly_plan']) * 3}")
    
    # Demo parallel workflow
    print("\n" + "="*60)
    print("DEMO: Parallel Workflow")
    print("="*60)
    
    parallel_result = coordinator.run_parallel_workflow(
        user_name="Bob",
        dietary_constraint=None,
        budget_per_meal=10.0
    )
    
    print(f"✅ Parallel workflow completed!")
    print(f"   User ID: {parallel_result['user_id']}")
    print(f"   Total Cost: ₹{parallel_result['total_cost']:.2f}")
    print(f"   Meals planned: {len(parallel_result['weekly_plan']) * 3}")
    
    if 'nutrition_summary' in parallel_result:
        nutrition = parallel_result['nutrition_summary']
        print(f"   Weekly Calories: {nutrition['total_weekly']['calories']:.0f}")
        print(f"   Avg Protein/Meal: {nutrition['average_per_meal']['protein']:.1f}g")
    
    # Show sample meal plan
    print("\n" + "="*60)
    print("SAMPLE MEAL PLAN (Monday)")
    print("="*60)
    
    monday_plan = sequential_result['weekly_plan'].get('Monday', {})
    for meal_type, meal_data in monday_plan.items():
        print(f"\n{meal_type.title()}: {meal_data['title']}")
        print(f"   Time: {meal_data['time_mins']} min | Cost: ₹{meal_data['cost']:.2f}")
        print(f"   Vegetarian: {'Yes' if meal_data['vegetarian'] else 'No'}")
    
    # Show sample shopping list
    print("\n" + "="*60)
    print("SAMPLE SHOPPING LIST (Top 5 Items)")
    print("="*60)
    
    shopping_items = list(sequential_result['shopping_list'].items())[:5]
    for item_key, item_data in shopping_items:
        print(f"{item_key}: {item_data['amount_needed']:.0f} units")
        print(f"   Store: {item_data['store']} | Cost: ₹{item_data['total_cost']:.2f}")
    
    print("\n" + "="*60)
    print("🎉 Capstone MVP Demo Completed Successfully!")
    print("="*60)
    print("Check logs/app.log for detailed execution logs")
    print("Check app.db for persisted data")

if __name__ == "__main__":
    main()
