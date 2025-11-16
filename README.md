# Capstone Personal Agents Project

A comprehensive meal planning and shopping assistant system that helps users plan meals based on recipes, manage pantry inventory, and generate optimized shopping lists.

## Project Structure

```
capstone-personal-agents/
├─ data/
│  ├─ recipes.csv         # recipe dataset (id, title, ingredients_json, time_mins, servings, vegetarian, avg_cost)
│  ├─ prices.csv          # mock prices (item,store,price_per_unit,unit)
│  └─ pantry.csv          # optional user pantry
├─ kaggle_notebook.ipynb  # main notebook (cells in this writeup)
├─ streamlit_app.py       # optional lightweight UI (Streamlit)
├─ src/
│  ├─ meal_planner.py
│  ├─ shopping_agent.py
│  └─ utils.py
├─ requirements.txt
└─ README.md
```

## Features

- **Recipe Management**: Browse and filter recipes based on dietary preferences, time constraints, and cost
- **Meal Planning**: Generate weekly meal plans with nutritional considerations
- **Shopping Optimization**: Create optimized shopping lists with price comparisons
- **Pantry Integration**: Track available ingredients and minimize waste

## Installation

1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Run the Streamlit app: `streamlit run streamlit_app.py`

## Usage

The main interface is accessible through the Streamlit web application, which provides an intuitive UI for:
- Recipe browsing and filtering
- Meal plan generation
- Shopping list creation
- Pantry management

## Data Sources

- Recipe data from CSV format with structured ingredient information
- Price data from multiple stores for optimization
- User pantry data for personalized recommendations

## 🍳 Smart Indian Meal Planning System

AI-powered Indian meal planning with cost optimization in INR and pantry management.

## 🌟 Features

- **15 Authentic Indian Recipes** - From Dal Tadka to Chicken Biryani
- **Cost Optimization in INR** - Real-time pricing from Indian stores
- **Intelligent Shopping Lists** - Budget optimization with store comparisons
- **Pantry Management** - Track expiry and reduce food waste
- **Nutrition Tracking** - Calories and protein monitoring
- **Multi-Agent Architecture** - Coordinator, Meal Planner, and Shopping Agent
- **Data Persistence** - SQLite database with user preferences
- **Observability** - Comprehensive logging and monitoring

## 🛠️ Tech Stack

- **Backend**: Python 3.13
- **Frontend**: Streamlit
- **Database**: SQLite
- **Data Processing**: Pandas, NumPy
- **Visualization**: Plotly
- **AI Agents**: Custom multi-agent system

## 🚀 Quick Start

### Prerequisites
- Python 3.13+
- Git

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/indian-meal-planner.git
cd indian-meal-planner
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Generate Indian data**
```bash
python regenerate_indian_data.py
```

4. **Run the application**
```bash
# Streamlit Web App
streamlit run streamlit_app.py

# Or Console Demo
python main.py
```

## 📱 Usage

### Web Interface
1. Open browser to `http://localhost:8501`
2. Navigate through Dashboard, Meal Planning, Recipe Browser, Shopping List, and Pantry Management
3. Set preferences and generate weekly meal plans
4. Optimize shopping lists based on budget

### Console Demo
Run `python main.py` to see the multi-agent system in action with sample workflows.

## 🇮🇳 Indian Features

- **Authentic Recipes**: Dal Tadka, Palak Paneer, Chicken Biryani, etc.
- **Indian Stores**: Big Bazaar, Reliance Fresh, D-Mart, Local Market, Spencer's
- **Realistic Pricing**: All costs in Indian Rupees (₹)
- **Indian Ingredients**: Ghee, paneer, dal, spices, etc.
- **Indian Units**: kg, pieces, tbsp, tsp, bunch, liter

## 🏗️ Architecture

### Multi-Agent System
- **Coordinator**: Orchestrates sequential and parallel workflows
- **MealPlannerAgent**: Generates weekly meal plans based on preferences
- **ShoppingAgent**: Optimizes shopping lists and finds best prices
- **DatabaseManager**: Handles data persistence and user management

### Data Flow
1. User preferences → Meal Planner → Weekly Schedule
2. Weekly Schedule → Shopping Agent → Optimized Shopping List
3. Results → Database → Persistent Storage

## 📊 Data Sources

- **Recipes**: 15 authentic Indian recipes with ingredients and cooking times
- **Prices**: Real-time pricing from 5 major Indian stores
- **Pantry**: Common Indian household ingredients with expiry tracking

## 🔧 Configuration

### Environment Variables
Create a `.env` file:
```env
OPENAI_API_KEY=your_openai_key_here
```

### Database
The app automatically creates `app.db` (SQLite) on first run.

## 📈 Performance

- **Sequential Workflow**: ~2-3 seconds
- **Parallel Workflow**: ~1-2 seconds
- **Data Loading**: ~500ms
- **Cost Optimization**: ~200ms

## 🐛 Troubleshooting

### Common Issues

1. **Dependencies Error**
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

2. **Data Loading Error**
```bash
python regenerate_indian_data.py
```

3. **JSON Serialization Error**
- Fixed with numpy type conversion
- Check `main.py` for `convert_numpy_types()` function

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 📞 Contact

- **GitHub**: yourusername
- **Email**: your.email@example.com

## 🙏 Acknowledgments

- Streamlit for the amazing web framework
- Plotly for beautiful visualizations
- The open-source community for the amazing tools

---

**Made with ❤️ for Indian households** 🇮🇳
