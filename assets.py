"""
Assets and media for Indian Meal Planning System
Food images, icons, and visual elements
"""

import streamlit as st
import base64
from pathlib import Path
import random

# Food emoji mappings for different recipe types
RECIPE_EMOJIS = {
    "dal": "🍛",
    "biryani": "🍗",
    "paneer": "🧀",
    "samosa": "🥟",
    "curry": "🍛",
    "rogan": "🍖",
    "chole": "🥘",
    "rajma": "🫘",
    "baingan": "🍆",
    "mutton": "🥩",
    "fish": "🐟",
    "chicken": "🍗",
    "aloo": "🥔",
    "gobi": "🥦",
    "palak": "🥬",
    "masoor": "🫘",
    "hyderabadi": "🍛",
    "tikka": "🍢"
}

# Ingredient emojis
INGREDIENT_EMOJIS = {
    "rice": "🍚",
    "dal": "🫘",
    "onion": "🧅",
    "tomato": "🍅",
    "garlic": "🧄",
    "ginger": "🫚",
    "turmeric": "🟡",
    "cumin": "🟤",
    "coriander": "🌿",
    "chili": "🌶️",
    "garam masala": "🔥",
    "paneer": "🧀",
    "chicken": "🍗",
    "potato": "🥔",
    "cauliflower": "🥦",
    "spinach": "🥬",
    "flour": "🌾",
    "oil": "🫒",
    "ghee": "🧈",
    "mustard seeds": "🌰",
    "curry leaves": "🍃",
    "green chilies": "🌶️",
    "lemon": "🍋",
    "yogurt": "🥛",
    "coconut": "🥥",
    "cashews": "🥜",
    "almonds": "🌰",
    "basmati rice": "🍚",
    "mint": "🌿",
    "cilantro": "🌿",
    "fish": "🐟",
    "mutton": "🥩"
}

# Floating food emojis for animation
FLOATING_FOODS = ["🍛", "🍗", "🥘", "🫓", "🍚", "🥬", "🌶️", "🧀", "🥟", "🍮", "🥔", "🥦", "🍅", "🧅", "🥛"]

def get_recipe_emoji(recipe_title):
    """Get appropriate emoji for a recipe based on its title"""
    title_lower = recipe_title.lower()
    for keyword, emoji in RECIPE_EMOJIS.items():
        if keyword in title_lower:
            return emoji
    return "🍽️"  # Default emoji

def get_ingredient_emoji(ingredient_name):
    """Get appropriate emoji for an ingredient"""
    ingredient_lower = ingredient_name.lower()
    for keyword, emoji in INGREDIENT_EMOJIS.items():
        if keyword in ingredient_lower:
            return emoji
    return "🥄"  # Default emoji

def create_food_watermark():
    """Create a food emoji watermark for the background"""
    food_string = " ".join(random.sample(FLOATING_FOODS, 10))
    return food_string

def add_floating_food():
    """Add floating food animations to the Streamlit app"""
    if 'floating_food_added' not in st.session_state:
        st.session_state.floating_food_added = True
        
        # Add floating food elements
        food_html = ""
        for i, food in enumerate(FLOATING_FOODS[:5]):
            left_position = 10 + (i * 15)
            animation_delay = i * 3
            food_html += f"""
            <div class="floating-food" style="left: {left_position}%; animation-delay: {animation_delay}s;">
                {food}
            </div>
            """
        
        st.markdown(f"""
        <style>
        {food_html}
        </style>
        """, unsafe_allow_html=True)

def create_recipe_card_html(recipe, is_vegetarian=None):
    """Create enhanced recipe card HTML with food emoji"""
    emoji = get_recipe_emoji(recipe.get('title', ''))
    
    if is_vegetarian is None:
        is_vegetarian = recipe.get('vegetarian', True)
    
    veg_class = "vegetarian" if is_vegetarian else "non-vegetarian"
    
    return f"""
    <div class="recipe-card {veg_class}">
        <div style="font-size: 2rem; margin-bottom: 0.5rem;">{emoji}</div>
        <h3>{recipe.get('title', 'Recipe')}</h3>
        <p>⏱️ {recipe.get('time_mins', 0)} minutes | 👥 {recipe.get('servings', 0)} servings | 💰 ₹{recipe.get('avg_cost', 0)}</p>
        <p>{'🥬 Vegetarian' if is_vegetarian else '🍗 Non-Vegetarian'}</p>
    </div>
    """

def create_shopping_item_html(item):
    """Create enhanced shopping list item HTML"""
    ingredient_name = item.get('item', 'Unknown')
    emoji = get_ingredient_emoji(ingredient_name)
    amount = item.get('amount', 0)
    unit = item.get('unit', '')
    store = item.get('store', 'Store')
    price = item.get('price_per_unit', 0)
    
    return f"""
    <div class="shopping-item">
        <div style="font-size: 1.5rem; margin-bottom: 0.5rem;">{emoji}</div>
        <strong>{ingredient_name}</strong><br>
        Amount: {amount} {unit}<br>
        Store: {store}<br>
        Price: ₹{price}/{unit}
    </div>
    """

def create_pantry_item_html(item):
    """Create enhanced pantry item HTML"""
    ingredient_name = item.get('item', 'Unknown')
    emoji = get_ingredient_emoji(ingredient_name)
    amount = item.get('amount', 0)
    unit = item.get('unit', '')
    expiry_date = item.get('expiry_date', '')
    
    # Check if item is expiring soon or expired
    from datetime import datetime
    today = datetime.now().date()
    expiry = datetime.strptime(expiry_date, '%Y-%m-%d').date() if expiry_date else today
    days_until_expiry = (expiry - today).days
    
    expiry_class = ""
    expiry_status = ""
    if days_until_expiry < 0:
        expiry_class = "expired"
        expiry_status = "❌ Expired"
    elif days_until_expiry <= 3:
        expiry_class = "expiring"
        expiry_status = "⏰ Expiring Soon"
    else:
        expiry_status = f"✅ Fresh ({days_until_expiry} days)"
    
    return f"""
    <div class="pantry-item {expiry_class}">
        <div style="font-size: 1.5rem; margin-bottom: 0.5rem;">{emoji}</div>
        <strong>{ingredient_name}</strong><br>
        Amount: {amount} {unit}<br>
        Expiry: {expiry_date}<br>
        Status: {expiry_status}
    </div>
    """

def show_success_celebration():
    """Show success celebration animation"""
    st.markdown("""
    <div class="success-celebration">🎉</div>
    """, unsafe_allow_html=True)

def create_loading_animation():
    """Create loading animation with food emojis"""
    return st.markdown("""
    <div class="loading-food">
        🍛 🍗 🥘 🫓 🍚
    </div>
    """, unsafe_allow_html=True)

def get_gradient_background():
    """Get gradient background CSS"""
    return """
    <style>
        .main {
            background: linear-gradient(135deg, 
                rgba(255, 107, 107, 0.1) 0%, 
                rgba(254, 202, 87, 0.1) 25%, 
                rgba(72, 199, 116, 0.1) 50%, 
                rgba(50, 152, 220, 0.1) 75%, 
                rgba(118, 75, 162, 0.1) 100%);
            background-size: 400% 400%;
            animation: gradientShift 15s ease infinite;
        }
        
        @keyframes gradientShift {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }
        
        .stApp {
            background-image: url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%23ff6b6b' fill-opacity='0.05'%3E%3Cpath d='M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E");
            background-attachment: fixed;
        }
    </style>
    """

def display_food_header():
    """Display animated food header"""
    st.markdown("""
    <div style="text-align: center; margin-bottom: 2rem;">
        <span class="food-emoji">🍛</span>
        <span class="food-emoji" style="animation-delay: 0.2s;">🍗</span>
        <span class="food-emoji" style="animation-delay: 0.4s;">🥟</span>
        <span class="food-emoji" style="animation-delay: 0.6s;">🫓</span>
        <span class="food-emoji" style="animation-delay: 0.8s;">🍮</span>
    </div>
    """, unsafe_allow_html=True)

def create_recipe_card(title, ingredients, time, cost, vegetarian):
    """Create a styled recipe card"""
    veg_icon = "🥬" if vegetarian else "🍗"
    return f"""
    <div class="recipe-card">
        <h3>{veg_icon} {title}</h3>
        <p><strong>⏱️ Time:</strong> {time} minutes</p>
        <p><strong>💰 Cost:</strong> ₹{cost}</p>
        <p><strong>🥘 Ingredients:</strong> {len(ingredients)} items</p>
    </div>
    """

def create_shopping_item(item, amount, store, cost):
    """Create a styled shopping list item"""
    return f"""
    <div class="shopping-item">
        <strong>🛒 {item}</strong> - {amount} units
        <br><small>🏪 {store} | 💰 ₹{cost}</small>
    </div>
    """

def create_pantry_item(item, amount, expiry_days):
    """Create a styled pantry item"""
    expiry_class = "expiring-soon" if expiry_days <= 7 else ""
    urgency = "⚠️" if expiry_days <= 7 else "✅"
    
    return f"""
    <div class="pantry-item {expiry_class}">
        <strong>{urgency} {item}</strong> - {amount}
        <br><small>📅 Expires in {expiry_days} days</small>
    </div>
    """
