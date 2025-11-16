import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import sys
import os
import importlib

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

# Import and reload to ensure latest changes
from src import meal_planner
importlib.reload(meal_planner)
from src.meal_planner import MealPlanner
from src.shopping_agent import ShoppingAgent
from src.utils import load_recipes, load_prices, load_pantry

# Set page config
st.set_page_config(
    page_title="Personal Meal Planning Assistant",
    page_icon="🍳",
    layout="wide"
)

# Initialize session state
if 'meal_planner' not in st.session_state:
    st.session_state.meal_planner = None
if 'shopping_agent' not in st.session_state:
    st.session_state.shopping_agent = None
if 'current_plan' not in st.session_state:
    st.session_state.current_plan = []
if 'shopping_list' not in st.session_state:
    st.session_state.shopping_list = pd.DataFrame()

def load_data():
    """Load all necessary data files."""
    try:
        recipes_df = load_recipes('data/recipes.csv')
        prices_df = load_prices('data/prices.csv')
        pantry_df = load_pantry('data/pantry.csv')
        return recipes_df, prices_df, pantry_df
    except FileNotFoundError as e:
        st.error(f"Data file not found: {e}")
        return None, None, None

def initialize_agents():
    """Initialize meal planner and shopping agent."""
    recipes_df, prices_df, pantry_df = load_data()
    
    if recipes_df is not None:
        st.session_state.meal_planner = MealPlanner('data/recipes.csv', 'data/pantry.csv')
        st.session_state.shopping_agent = ShoppingAgent('data/prices.csv')
        return True
    return False

def main():
    st.header("🍳 Smart Indian Meal Planning System")
    st.markdown("AI-powered Indian meal planning with cost optimization in INR and pantry management")
    
    # Initialize data
    if st.session_state.meal_planner is None:
        if not initialize_agents():
            st.error("Could not initialize the application. Please check data files.")
            return
    
    # Sidebar navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox("Choose a page", [
        "Dashboard", 
        "Meal Planning", 
        "Recipe Browser", 
        "Shopping List", 
        "Pantry Management",
        "Analytics"
    ])
    
    if page == "Dashboard":
        show_dashboard()
    elif page == "Meal Planning":
        show_meal_planning()
    elif page == "Recipe Browser":
        show_recipe_browser()
    elif page == "Shopping List":
        show_shopping_list()
    elif page == "Pantry Management":
        show_pantry_management()
    elif page == "Analytics":
        show_analytics()

def show_dashboard():
    st.header("📊 Dashboard")
    
    # Load data for overview
    recipes_df, prices_df, pantry_df = load_data()
    
    if recipes_df is None:
        return
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Recipes", len(recipes_df))
    
    with col2:
        vegetarian_count = recipes_df['vegetarian'].sum()
        st.metric("Vegetarian Recipes", vegetarian_count)
    
    with col3:
        avg_cost = recipes_df['avg_cost'].mean()
        st.metric("Avg Recipe Cost", f"₹{avg_cost:.2f}")
    
    with col4:
        avg_time = recipes_df['time_mins'].mean()
        st.metric("Avg Cook Time", f"{avg_time:.0f} min")
    
    # Recipe distribution charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Recipe Categories")
        if not recipes_df.empty and 'vegetarian' in recipes_df.columns:
            veg_counts = recipes_df['vegetarian'].value_counts()
            if len(veg_counts) > 0:
                fig = px.pie(
                    values=veg_counts.values, 
                    names=veg_counts.index.map({True: 'Vegetarian', False: 'Non-Vegetarian'}),
                    title="Dietary Distribution"
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.warning("No recipe data available")
        else:
            st.warning("No recipe data available")
    
    with col2:
        st.subheader("Cost Distribution")
        if not recipes_df.empty and 'avg_cost' in recipes_df.columns:
            fig = px.histogram(
                recipes_df, 
                x='avg_cost', 
                nbins=10,
                title="Recipe Cost Distribution",
                labels={'avg_cost': 'Average Cost (₹)', 'count': 'Number of Recipes'}
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("No cost data available")
    
    # Pantry status
    st.subheader("🥫 Pantry Status")
    if pantry_df is not None and not pantry_df.empty:
        # Show items expiring soon
        pantry_df['days_until_expiry'] = (pantry_df['expiry_date'] - pd.Timestamp.now()).dt.days
        expiring_soon = pantry_df[pantry_df['days_until_expiry'] <= 7].sort_values('days_until_expiry')
        
        if not expiring_soon.empty:
            st.warning("⚠️ Items expiring soon:")
            st.dataframe(
                expiring_soon[['item', 'amount', 'unit', 'expiry_date', 'days_until_expiry']],
                use_container_width=True
            )
        else:
            st.success("✅ No items expiring in the next 7 days!")
    else:
        st.info("No pantry data available.")

def show_meal_planning():
    st.header("🗓️ Meal Planning")
    
    # Preferences
    st.subheader("Set Your Preferences")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        vegetarian = st.selectbox("Dietary Preference", ["All", "Vegetarian Only", "Non-Vegetarian Only"])
    
    with col2:
        max_time = st.slider("Maximum cooking time (minutes)", 15, 120, 60)
    
    with col3:
        max_cost = st.slider("Maximum cost per meal (₹)", 50.0, 500.0, 200.0, 10.0)
    
    # Convert preferences
    veg_preference = None
    if vegetarian == "Vegetarian Only":
        veg_preference = True
    elif vegetarian == "Non-Vegetarian Only":
        veg_preference = False
    
    # Generate plan button
    if st.button("🎲 Generate Weekly Meal Plan"):
        preferences = {
            'vegetarian': veg_preference,
            'max_time': max_time,
            'max_cost': max_cost
        }
        
        with st.spinner("Generating your personalized meal plan..."):
            plan = st.session_state.meal_planner.generate_weekly_plan(preferences)
            st.session_state.current_plan = plan
            st.success("Meal plan generated successfully!")
    
    # Display current plan
    if st.session_state.current_plan:
        st.subheader("Your Weekly Meal Plan")
        
        # Create a nice display of the meal plan
        for meal in st.session_state.current_plan:
            with st.expander(f"📅 {meal['day']}: {meal['recipe_title']}"):
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.write(f"⏱️ Time: {meal['time_mins']} minutes")
                    st.write(f"👥 Servings: {meal['servings']}")
                    st.write(f"🥬 Vegetarian: {'Yes' if meal['vegetarian'] else 'No'}")
                
                with col2:
                    st.write(f"💰 Cost: ₹{meal['estimated_cost']:.2f}")
                    nutrition = meal['nutrition']
                    st.write(f"🔥 Calories: {nutrition['calories']:.0f}")
                    st.write(f"🥩 Protein: {nutrition['protein']:.1f}g")
                
                with col3:
                    if meal['missing_ingredients']:
                        st.write("🛒 Missing ingredients:")
                        for item, amount in meal['missing_ingredients'].items():
                            st.write(f"  • {item}: {amount}")
                    else:
                        st.write("✅ All ingredients available!")
        
        # Summary
        summary = st.session_state.meal_planner.get_weekly_summary()
        st.subheader("📈 Weekly Summary")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Cost", f"₹{summary['total_cost']:.2f}")
        
        with col2:
            st.metric("Total Cooking Time", f"{summary['total_time']} min")
        
        with col3:
            st.metric("Avg Cost/Meal", f"₹{summary['avg_cost_per_meal']:.2f}")
        
        with col4:
            st.metric("Vegetarian Meals", f"{summary['vegetarian_meals']}/7")
        
        # Generate shopping list
        if st.button("🛒 Generate Shopping List"):
            all_missing = st.session_state.meal_planner.get_shopping_list()
            shopping_list = st.session_state.shopping_agent.create_shopping_list(all_missing)
            st.session_state.shopping_list = shopping_list
            st.success("Shopping list generated! Check the Shopping List page.")

def show_recipe_browser():
    st.header("📖 Recipe Browser")
    
    recipes_df, _, _ = load_data()
    if recipes_df is None:
        return
    
    # Filters
    st.subheader("Filter Recipes")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        dietary_filter = st.selectbox("Dietary", ["All", "Vegetarian", "Non-Vegetarian"])
    
    with col2:
        max_time_filter = st.slider("Max Time (min)", 0, 120, 60)
    
    with col3:
        max_cost_filter = st.slider("Max Cost (₹)", 0.0, 500.0, 300.0, 10.0)
    
    # Apply filters
    filtered_recipes = recipes_df.copy()
    
    if dietary_filter != "All":
        if dietary_filter == "Vegetarian":
            filtered_recipes = filtered_recipes[filtered_recipes['vegetarian'] == True]
        else:
            filtered_recipes = filtered_recipes[filtered_recipes['vegetarian'] == False]
    
    filtered_recipes = filtered_recipes[
        (filtered_recipes['time_mins'] <= max_time_filter) &
        (filtered_recipes['avg_cost'] <= max_cost_filter)
    ]
    
    st.write(f"Found {len(filtered_recipes)} recipes")
    
    # Display recipes
    for _, recipe in filtered_recipes.iterrows():
        with st.expander(f"🍽️ {recipe['title']}"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"⏱️ Time: {recipe['time_mins']} minutes")
                st.write(f"👥 Servings: {recipe['servings']}")
                st.write(f"🥬 Vegetarian: {'Yes' if recipe['vegetarian'] else 'No'}")
                st.write(f"💰 Average Cost: ₹{recipe['avg_cost']:.2f}")
            
            with col2:
                st.write("🥘 Ingredients:")
                for ingredient in recipe['ingredients']:
                    st.write(f"  • {ingredient['amount']}{ingredient['unit']} {ingredient['name']}")
            
            # Add to meal plan button
            if st.button(f"Add to Plan", key=f"add_{recipe['id']}"):
                days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
                selected_day = st.selectbox("Select day:", days, key=f"day_{recipe['id']}")
                if st.button("Confirm", key=f"confirm_{recipe['id']}"):
                    success = st.session_state.meal_planner.add_custom_meal(selected_day, recipe['id'])
                    if success:
                        st.success(f"Added {recipe['title']} to {selected_day}!")
                    else:
                        st.error("Failed to add recipe to plan.")

def show_shopping_list():
    st.header("🛒 Shopping List")
    
    if st.session_state.shopping_list.empty:
        st.info("No shopping list generated yet. Go to Meal Planning to generate a list.")
        return
    
    # Display shopping list
    st.subheader("Your Shopping List")
    
    # Store optimization
    store_groups = st.session_state.shopping_agent.optimize_store_visits(st.session_state.shopping_list)
    
    if store_groups:
        for store, items in store_groups.items():
            st.write(f"### 🏪 {store}")
            
            # Create dataframe for this store
            store_items = [item for item in items if '_total_cost' not in item]
            if store_items:
                store_df = pd.DataFrame(store_items)
                st.dataframe(store_df, use_container_width=True)
                
                # Show total for this store
                total_cost = sum(item['estimated_cost'] for item in store_items)
                st.write(f"**Store Total: ₹{total_cost:.2f}**")
            
            st.divider()
    
    # Cost summary
    cost_summary = st.session_state.shopping_agent.calculate_total_cost(st.session_state.shopping_list)
    
    st.subheader("💰 Cost Summary")
    col1, col2 = st.columns(2)
    
    with col1:
        st.metric("Total Cost", f"₹{cost_summary['total_cost']:.2f}")
        st.metric("Number of Items", cost_summary['item_count'])
    
    with col2:
        st.write("**Cost by Store:**")
        for store, cost in cost_summary['store_breakdown'].items():
            if store != 'unknown':
                st.write(f"• {store}: ₹{cost:.2f}")
    
    # Budget optimization
    st.subheader("💳 Budget Optimization")
    budget = st.number_input("Enter your budget:", min_value=0.0, value=50.0, step=5.0)
    
    if st.button("Optimize for Budget"):
        optimization = st.session_state.shopping_agent.budget_optimization(st.session_state.shopping_list, budget)
        
        if optimization['within_budget']:
            st.success(f"✅ Your shopping list is within budget! Remaining: ₹{optimization['remaining_budget']:.2f}")
        else:
            st.warning(f"⚠️ Over budget by ₹{optimization['budget_shortage']:.2f}")
            st.write("Suggested items to remove:")
            for item in optimization['removed_items']:
                st.write(f"• {item}")

def show_pantry_management():
    st.header("🥫 Pantry Management")
    
    pantry_df = load_pantry('data/pantry.csv')
    if pantry_df is None or pantry_df.empty:
        st.info("No pantry data available.")
        return
    
    # Display current pantry
    st.subheader("Current Pantry Items")
    
    # Calculate days until expiry
    pantry_df['days_until_expiry'] = (pantry_df['expiry_date'] - pd.Timestamp.now()).dt.days
    
    # Color code by expiry status
    def get_expiry_color(days):
        if days <= 0:
            return "🔴 Expired"
        elif days <= 3:
            return "🟠 Expiring Soon"
        elif days <= 7:
            return "🟡 Use Soon"
        else:
            return "🟢 Fresh"
    
    pantry_df['expiry_status'] = pantry_df['days_until_expiry'].apply(get_expiry_color)
    
    # Display with status
    display_df = pantry_df[['item', 'amount', 'unit', 'expiry_date', 'expiry_status']]
    st.dataframe(display_df, use_container_width=True)
    
    # Add new item form
    st.subheader("Add New Item")
    with st.form("add_pantry_item"):
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            item_name = st.text_input("Item Name")
        
        with col2:
            amount = st.number_input("Amount", min_value=0.0, step=0.1)
        
        with col3:
            unit = st.selectbox("Unit", ["g", "kg", "ml", "l", "pieces"])
        
        with col4:
            expiry_date = st.date_input("Expiry Date")
        
        submitted = st.form_submit_button("Add Item")
        
        if submitted and item_name and amount > 0:
            st.success(f"Added {amount}{unit} of {item_name} to pantry!")
            # In a real app, this would update the CSV file

def show_analytics():
    st.header("📊 Analytics")
    
    recipes_df, prices_df, pantry_df = load_data()
    if recipes_df is None:
        return
    
    # Recipe analytics
    st.subheader("Recipe Analytics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Cost vs Time scatter plot
        fig = px.scatter(
            recipes_df, 
            x='time_mins', 
            y='avg_cost',
            color='vegetarian',
            title="Cost vs Cooking Time",
            labels={
                'time_mins': 'Cooking Time (minutes)',
                'avg_cost': 'Average Cost (₹)',
                'vegetarian': 'Dietary'
            }
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Distribution of cooking times
        fig = px.histogram(
            recipes_df,
            x='time_mins',
            color='vegetarian',
            title="Distribution of Cooking Times",
            labels={'time_mins': 'Cooking Time (minutes)', 'count': 'Number of Recipes'}
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Price analytics
    st.subheader("Price Analytics")
    
    if prices_df is not None:
        # Store price comparison
        store_comparison = st.session_state.shopping_agent.compare_store_prices(
            ['spaghetti', 'eggs', 'chicken breast', 'rice']
        )
        
        if not store_comparison.empty:
            fig = px.bar(
                store_comparison,
                x='store',
                y='total_cost',
                title="Store Price Comparison for Common Items",
                labels={'total_cost': 'Total Cost (₹)', 'store': 'Store'}
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Most expensive vs cheapest items
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Most Expensive Items:**")
            most_expensive = prices_df.groupby('item')['price_per_unit'].max().sort_values(ascending=False).head(5)
            st.dataframe(most_expensive)
        
        with col2:
            st.write("**Cheapest Items:**")
            cheapest = prices_df.groupby('item')['price_per_unit'].min().sort_values().head(5)
            st.dataframe(cheapest)

if __name__ == "__main__":
    main()
