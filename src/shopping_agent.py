import pandas as pd
from typing import Dict, List, Tuple, Optional
from .utils import load_prices, generate_shopping_list

class ShoppingAgent:
    def __init__(self, prices_path: str):
        self.prices_df = load_prices(prices_path)
        self.shopping_history = []
        
    def create_shopping_list(self, required_items: Dict[str, float]) -> pd.DataFrame:
        """Create optimized shopping list from required items."""
        return generate_shopping_list(required_items, self.prices_df)
    
    def find_best_prices(self, items: List[str]) -> pd.DataFrame:
        """Find best prices for specific items across all stores."""
        price_comparison = []
        
        for item in items:
            matching_prices = self.prices_df[self.prices_df['item'].str.lower() == item.lower()]
            
            if not matching_prices.empty:
                # Find the best price
                best_price = matching_prices.loc[matching_prices['price_per_unit'].idxmin()]
                
                price_comparison.append({
                    'item': item,
                    'best_price': best_price['price_per_unit'],
                    'best_store': best_price['store'],
                    'unit': best_price['unit'],
                    'all_stores': matching_prices[['store', 'price_per_unit', 'unit']].to_dict('records')
                })
            else:
                price_comparison.append({
                    'item': item,
                    'best_price': 0.0,
                    'best_store': 'Not Found',
                    'unit': 'unknown',
                    'all_stores': []
                })
        
        return pd.DataFrame(price_comparison)
    
    def optimize_store_visits(self, shopping_list: pd.DataFrame) -> Dict[str, List[Dict]]:
        """Optimize shopping by grouping items by store to minimize trips."""
        store_groups = {}
        
        for _, item in shopping_list.iterrows():
            store = item['recommended_store']
            if store == 'unknown':
                continue
                
            if store not in store_groups:
                store_groups[store] = []
            
            store_groups[store].append({
                'item': item['item'],
                'amount_needed': item['amount_needed'],
                'unit': item['unit'],
                'estimated_cost': item['estimated_cost']
            })
        
        # Calculate total cost per store
        for store in store_groups:
            total_cost = sum(item['estimated_cost'] for item in store_groups[store])
            store_groups[store].append({'_total_cost': total_cost})
        
        return store_groups
    
    def calculate_total_cost(self, shopping_list: pd.DataFrame) -> Dict[str, float]:
        """Calculate total cost and breakdown by store."""
        total_cost = shopping_list['estimated_cost'].sum()
        
        store_costs = shopping_list.groupby('recommended_store')['estimated_cost'].sum().to_dict()
        
        return {
            'total_cost': total_cost,
            'store_breakdown': store_costs,
            'item_count': len(shopping_list)
        }
    
    def suggest_alternatives(self, item: str, budget: float) -> List[Dict]:
        """Suggest alternative ingredients or cheaper options."""
        # Find similar items or cheaper alternatives
        alternatives = []
        
        # Look for items with similar names or categories
        matching_prices = self.prices_df[self.prices_df['item'].str.lower().str.contains(item.lower(), na=False)]
        
        if not matching_prices.empty:
            # Sort by price
            sorted_matches = matching_prices.sort_values('price_per_unit')
            
            for _, match in sorted_matches.iterrows():
                if match['price_per_unit'] <= budget:
                    alternatives.append({
                        'item': match['item'],
                        'store': match['store'],
                        'price_per_unit': match['price_per_unit'],
                        'unit': match['unit']
                    })
        
        return alternatives
    
    def track_purchase(self, items_purchased: List[Dict], total_spent: float):
        """Track shopping purchases for history and analytics."""
        purchase_record = {
            'date': pd.Timestamp.now(),
            'items': items_purchased,
            'total_spent': total_spent,
            'item_count': len(items_purchased)
        }
        
        self.shopping_history.append(purchase_record)
    
    def get_spending_analytics(self) -> Dict:
        """Get analytics about spending patterns."""
        if not self.shopping_history:
            return {}
        
        total_spent = sum(purchase['total_spent'] for purchase in self.shopping_history)
        avg_trip_cost = total_spent / len(self.shopping_history)
        
        # Most frequently purchased items
        item_frequency = {}
        for purchase in self.shopping_history:
            for item in purchase['items']:
                item_name = item['item']
                item_frequency[item_name] = item_frequency.get(item_name, 0) + 1
        
        most_common = sorted(item_frequency.items(), key=lambda x: x[1], reverse=True)[:5]
        
        return {
            'total_spent': total_spent,
            'number_of_trips': len(self.shopping_history),
            'avg_trip_cost': avg_trip_cost,
            'most_common_items': most_common,
            'last_purchase_date': self.shopping_history[-1]['date']
        }
    
    def compare_store_prices(self, item_list: List[str]) -> pd.DataFrame:
        """Compare prices for multiple items across different stores."""
        stores = self.prices_df['store'].unique()
        comparison_data = []
        
        for store in stores:
            store_data = {'store': store}
            total_cost = 0.0
            available_items = 0
            
            for item in item_list:
                item_price = self.prices_df[
                    (self.prices_df['store'] == store) & 
                    (self.prices_df['item'].str.lower() == item.lower())
                ]
                
                if not item_price.empty:
                    price = item_price.iloc[0]['price_per_unit']
                    store_data[f'{item}_price'] = price
                    total_cost += price
                    available_items += 1
                else:
                    store_data[f'{item}_price'] = None
            
            store_data['total_available_items'] = available_items
            store_data['total_cost'] = total_cost if available_items > 0 else None
            store_data['availability_rate'] = available_items / len(item_list)
            
            comparison_data.append(store_data)
        
        return pd.DataFrame(comparison_data)
    
    def budget_optimization(self, shopping_list: pd.DataFrame, budget: float) -> Dict:
        """Optimize shopping list to fit within budget."""
        current_total = shopping_list['estimated_cost'].sum()
        
        if current_total <= budget:
            return {
                'within_budget': True,
                'remaining_budget': budget - current_total,
                'optimized_list': shopping_list
            }
        
        # Sort items by cost (remove expensive items first)
        sorted_items = shopping_list.sort_values('estimated_cost', ascending=False)
        optimized_list = shopping_list.copy()
        current_cost = current_total
        
        items_to_remove = []
        for _, item in sorted_items.iterrows():
            if current_cost <= budget:
                break
            
            # Remove this item
            items_to_remove.append(item['item'])
            current_cost -= item['estimated_cost']
        
        optimized_list = optimized_list[~optimized_list['item'].isin(items_to_remove)]
        
        return {
            'within_budget': False,
            'original_total': current_total,
            'optimized_total': current_cost,
            'budget_shortage': current_total - budget,
            'removed_items': items_to_remove,
            'optimized_list': optimized_list
        }
    
    def seasonal_recommendations(self, season: str) -> List[Dict]:
        """Provide seasonal ingredient recommendations based on typical pricing."""
        seasonal_items = {
            'spring': ['asparagus', 'spinach', 'strawberries', 'peas', 'lettuce'],
            'summer': ['tomatoes', 'corn', 'bell peppers', 'zucchini', 'berries'],
            'fall': ['pumpkin', 'apples', 'squash', 'sweet potatoes', 'brussels sprouts'],
            'winter': ['carrots', 'potatoes', 'onions', 'garlic', 'citrus']
        }
        
        recommendations = []
        
        if season.lower() in seasonal_items:
            for item in seasonal_items[season.lower()]:
                item_prices = self.prices_df[self.prices_df['item'].str.lower() == item.lower()]
                
                if not item_prices.empty:
                    best_price = item_prices.loc[item_prices['price_per_unit'].idxmin()]
                    recommendations.append({
                        'item': item,
                        'season': season,
                        'best_store': best_price['store'],
                        'price_per_unit': best_price['price_per_unit'],
                        'unit': best_price['unit']
                    })
        
        return recommendations
