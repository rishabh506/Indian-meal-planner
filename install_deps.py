import subprocess
import sys
import os

# Change to the project directory
project_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(project_dir)

print(f"Installing dependencies from: {project_dir}")

# Install dependencies
try:
    subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], check=True)
    print("✅ Dependencies installed successfully!")
except subprocess.CalledProcessError as e:
    print(f"❌ Error installing dependencies: {e}")
    print("\nTry installing manually:")
    print("pip install plotly openai python-dotenv requests numpy pandas scikit-learn streamlit gradio tqdm")
