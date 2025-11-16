import subprocess
import sys
import os

# Change to the project directory
project_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(project_dir)

print(f"Running Streamlit app from: {project_dir}")
print("Starting server...")

# Run streamlit
try:
    subprocess.run([sys.executable, "-m", "streamlit", "run", "streamlit_app.py"], check=True)
except subprocess.CalledProcessError as e:
    print(f"Error running Streamlit: {e}")
except KeyboardInterrupt:
    print("\nApp stopped by user.")
