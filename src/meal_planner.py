import pandas as pd
import random
from typing import List, Dict, Tuple
from datetime import datetime, timedelta
from .utils import (
    load_recipes, load_pantry, filter_recipes_by_preferences,
    calculate_recipe_cost, check_pantry_availability, get_nutritional_info
)

class MealPlanner:
    def __init__(self, recipes_path: str, pantry_path: str):
        self.recipes_df = load_recipes(recipes_path)
        self.pantry_df = load_pantry(pantry_path)
        self.meal_plan = []
        
    def generate_weekly_plan(self, preferences: Dict = None) -> List[Dict]:
        """Generate a weekly meal plan based on preferences."""
        if preferences is None:
            preferences = {}
        
        # Filter recipes based on preferences
        filtered_recipes = filter_recipes_by_preferences(
            self.recipes_df,
            vegetarian=preferences.get('vegetarian'),
            max_time=preferences.get('max_time'),
            max_cost=preferences.get('max_cost')
        )
        
        if filtered_recipes.empty:
            filtered_recipes = self.recipes_df  # Fallback to all recipes
        
        # Generate 7-day meal plan
        weekly_plan = []
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        
        for day in days:
            # Select a recipe (with some variety)
            available_recipes = filtered_recipes.copy()
            
            # Avoid repeating recipes in the same week
            used_recipes = [meal['recipe_id'] for meal in weekly_plan]
            available_recipes = available_recipes[~available_recipes['id'].isin(used_recipes)]
            
            if available_recipes.empty:
                # If all recipes have been used, allow repeats
                available_recipes = filtered_recipes
            
            # Select recipe with weighted probability (favor quicker, cheaper meals on weekdays)
            if day in ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']:
                # Weekday preference: quicker meals
                weights = 1 / (available_recipes['time_mins'] + 1)
            else:
                # Weekend: more flexible
                weights = pd.Series([1] * len(available_recipes))
            
            weights = weights / weights.sum()
            selected_recipe = available_recipes.sample(1, weights=weights).iloc[0]
            
            # Calculate missing ingredients
            missing_items = check_pantry_availability(selected_recipe['ingredients'], self.pantry_df)
            
            # Get nutritional info
            nutrition = get_nutritional_info(selected_recipe['ingredients'])
            
            meal = {
                'day': day,
                'recipe_id': selected_recipe['id'],
                'recipe_title': selected_recipe['title'],
                'time_mins': selected_recipe['time_mins'],
                'servings': selected_recipe['servings'],
                'vegetarian': selected_recipe['vegetarian'],
                'estimated_cost': selected_recipe['avg_cost'],
                'missing_ingredients': missing_items,
                'nutrition': nutrition,
                'ingredients': selected_recipe['ingredients']
            }
            
            weekly_plan.append(meal)
        
        self.meal_plan = weekly_plan
        return weekly_plan
    
    def get_weekly_summary(self) -> Dict:
        """Get summary statistics for the weekly meal plan."""
        if not self.meal_plan:
            return {}
        
        total_cost = sum(meal['estimated_cost'] for meal in self.meal_plan)
        total_time = sum(meal['time_mins'] for meal in self.meal_plan)
        vegetarian_meals = sum(1 for meal in self.meal_plan if meal['vegetarian'])
        
        # Aggregate nutrition
        total_nutrition = {
            'calories': sum(meal['nutrition']['calories'] for meal in self.meal_plan),
            'protein': sum(meal['nutrition']['protein'] for meal in self.meal_plan),
            'carbs': sum(meal['nutrition']['carbs'] for meal in self.meal_plan),
            'fat': sum(meal['nutrition']['fat'] for meal in self.meal_plan)
        }
        
        # Aggregate all missing ingredients
        all_missing = {}
        for meal in self.meal_plan:
            for ingredient, amount in meal['missing_ingredients'].items():
                all_missing[ingredient] = all_missing.get(ingredient, 0) + amount
        
        return {
            'total_cost': total_cost,
            'total_time': total_time,
            'avg_cost_per_meal': total_cost / len(self.meal_plan),
            'avg_time_per_meal': total_time / len(self.meal_plan),
            'vegetarian_meals': vegetarian_meals,
            'non_vegetarian_meals': len(self.meal_plan) - vegetarian_meals,
            'total_nutrition': total_nutrition,
            'all_missing_ingredients': all_missing
        }
    
    def add_custom_meal(self, day: str, recipe_id: int) -> bool:
        """Add a custom meal to a specific day."""
        recipe = self.recipes_df[self.recipes_df['id'] == recipe_id]
        if recipe.empty:
            return False
        
        recipe = recipe.iloc[0]
        missing_items = check_pantry_availability(recipe['ingredients'], self.pantry_df)
        nutrition = get_nutritional_info(recipe['ingredients'])
        
        meal = {
            'day': day,
            'recipe_id': recipe['id'],
            'recipe_title': recipe['title'],
            'time_mins': recipe['time_mins'],
            'servings': recipe['servings'],
            'vegetarian': recipe['vegetarian'],
            'estimated_cost': recipe['avg_cost'],
            'missing_ingredients': missing_items,
            'nutrition': nutrition,
            'ingredients': recipe['ingredients']
        }
        
        # Remove existing meal for that day if it exists
        self.meal_plan = [m for m in self.meal_plan if m['day'] != day]
        self.meal_plan.append(meal)
        
        return True
    
    def remove_meal(self, day: str) -> bool:
        """Remove meal for a specific day."""
        original_length = len(self.meal_plan)
        self.meal_plan = [m for m in self.meal_plan if m['day'] != day]
        return len(self.meal_plan) < original_length
    
    def get_meal_for_day(self, day: str) -> Dict:
        """Get the meal planned for a specific day."""
        for meal in self.meal_plan:
            if meal['day'] == day:
                return meal
        return {}
    
    def optimize_for_cost(self) -> List[Dict]:
        """Optimize meal plan for lowest cost."""
        if not self.meal_plan:
            return []
        
        # Sort recipes by cost and replace expensive meals
        sorted_recipes = self.recipes_df.sort_values('avg_cost')
        
        optimized_plan = []
        for meal in self.meal_plan:
            # Find cheaper alternatives with similar characteristics
            alternatives = sorted_recipes[
                (sorted_recipes['vegetarian'] == meal['vegetarian']) &
                (sorted_recipes['time_mins'] <= meal['time_mins'] + 15)  # Allow 15 min more
            ]
            
            if not alternatives.empty:
                # Pick the cheapest alternative
                new_recipe = alternatives.iloc[0]
                missing_items = check_pantry_availability(new_recipe['ingredients'], self.pantry_df)
                nutrition = get_nutritional_info(new_recipe['ingredients'])
                
                optimized_meal = {
                    'day': meal['day'],
                    'recipe_id': new_recipe['id'],
                    'recipe_title': new_recipe['title'],
                    'time_mins': new_recipe['time_mins'],
                    'servings': new_recipe['servings'],
                    'vegetarian': new_recipe['vegetarian'],
                    'estimated_cost': new_recipe['avg_cost'],
                    'missing_ingredients': missing_items,
                    'nutrition': nutrition,
                    'ingredients': new_recipe['ingredients']
                }
                optimized_plan.append(optimized_meal)
            else:
                optimized_plan.append(meal)
        
        self.meal_plan = optimized_plan
        return optimized_plan
    
    def get_shopping_list(self) -> Dict[str, float]:
        """Get consolidated shopping list for all meals."""
        all_missing = {}
        
        for meal in self.meal_plan:
            for ingredient, amount in meal['missing_ingredients'].items():
                all_missing[ingredient] = all_missing.get(ingredient, 0) + amount
        
        return all_missing
