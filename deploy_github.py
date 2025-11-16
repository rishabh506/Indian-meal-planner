#!/usr/bin/env python3
"""
GitHub Deployment Script for Indian Meal Planning System
Step-by-step guide to deploy to GitHub
"""

import os
import subprocess
import sys
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"\n🔄 {description}")
    print(f"Command: {command}")
    
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ Success: {result.stdout.strip()}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error: {e.stderr.strip()}")
        return False

def check_git_installed():
    """Check if Git is installed"""
    try:
        result = subprocess.run(['git', '--version'], capture_output=True, text=True)
        print(f"✅ Git is installed: {result.stdout.strip()}")
        return True
    except FileNotFoundError:
        print("❌ Git is not installed. Please install Git first.")
        print("Download from: https://git-scm.com/downloads")
        return False

def main():
    """Main deployment function"""
    print("🚀 GitHub Deployment Guide for Indian Meal Planning System")
    print("=" * 60)
    
    # Check prerequisites
    if not check_git_installed():
        sys.exit(1)
    
    print("\n📋 Follow these steps to deploy to GitHub:")
    print("=" * 60)
    
    steps = [
        {
            "command": "git init",
            "description": "Initialize Git repository"
        },
        {
            "command": "git add .",
            "description": "Add all files to staging"
        },
        {
            "command": 'git commit -m "Initial commit: Indian Meal Planning System"',
            "description": "Create initial commit"
        },
        {
            "command": "git branch -M main",
            "description": "Set main branch"
        },
        {
            "command": "# Go to GitHub.com and create a new repository",
            "description": "Create GitHub repository (manual step)"
        },
        {
            "command": "git remote add origin https://github.com/YOUR_USERNAME/indian-meal-planner.git",
            "description": "Add remote (replace YOUR_USERNAME)"
        },
        {
            "command": "git push -u origin main",
            "description": "Push to GitHub"
        }
    ]
    
    print("\n📝 Step-by-step commands:")
    for i, step in enumerate(steps, 1):
        print(f"\n{i}. {step['description']}")
        print(f"   Command: {step['command']}")
    
    print("\n" + "=" * 60)
    print("🎯 AUTOMATION START")
    print("=" * 60)
    
    # Automated steps
    automated_steps = [
        ("git init", "Initialize Git repository"),
        ("git add .", "Add all files to staging"),
        ('git commit -m "Initial commit: Indian Meal Planning System"', "Create initial commit"),
        ("git branch -M main", "Set main branch")
    ]
    
    for command, description in automated_steps:
        if not run_command(command, description):
            print(f"\n⚠️  Failed at: {description}")
            print("Please run this command manually and continue.")
            break
    
    print("\n" + "=" * 60)
    print("🎯 MANUAL STEPS NEEDED")
    print("=" * 60)
    
    manual_steps = [
        "1. Go to https://github.com and create a new repository",
        "2. Name it 'indian-meal-planner' (or your choice)",
        "3. Make it Public (for free deployment)",
        "4. Don't initialize with README (we already have one)",
        "5. Copy the repository URL",
        "6. Run: git remote add origin https://github.com/YOUR_USERNAME/indian-meal-planner.git",
        "7. Run: git push -u origin main"
    ]
    
    for step in manual_steps:
        print(f"   {step}")
    
    print("\n" + "=" * 60)
    print("🌐 DEPLOYMENT OPTIONS")
    print("=" * 60)
    
    deployment_options = [
        {
            "platform": "Streamlit Cloud",
            "url": "https://share.streamlit.io/",
            "steps": [
                "1. Connect your GitHub account",
                "2. Select your repository",
                "3. Set main file: streamlit_app.py",
                "4. Click 'Deploy'"
            ]
        },
        {
            "platform": "Heroku",
            "url": "https://www.heroku.com/",
            "steps": [
                "1. Create Procfile (web: streamlit run streamlit_app.py --server.port=$PORT --server.address=0.0.0.0)",
                "2. Create runtime.txt (python-3.13.0)",
                "3. Connect GitHub repository",
                "4. Deploy automatically"
            ]
        },
        {
            "platform": "PythonAnywhere",
            "url": "https://www.pythonanywhere.com/",
            "steps": [
                "1. Create free account",
                "2. Upload files via Web interface",
                "3. Install requirements",
                "4. Configure web app"
            ]
        }
    ]
    
    for option in deployment_options:
        print(f"\n🚀 {option['platform']}")
        print(f"   URL: {option['url']}")
        for step in option['steps']:
            print(f"   {step}")
    
    print("\n" + "=" * 60)
    print("📊 STREAMLIT CLOUD DEPLOYMENT (Recommended)")
    print("=" * 60)
    
    streamlit_steps = [
        "1. Go to https://share.streamlit.io/",
        "2. Click 'Connect with GitHub'",
        "3. Authorize Streamlit",
        "4. Select your repository",
        "5. Select 'main' branch",
        "6. Set main file: streamlit_app.py",
        "7. Click 'Deploy'",
        "8. Wait for deployment (2-3 minutes)",
        "9. Your app will be live at: https://share.streamlit.io/YOUR_USERNAME/indian-meal-planner/main"
    ]
    
    for step in streamlit_steps:
        print(f"   {step}")
    
    print("\n" + "=" * 60)
    print("✅ PRE-DEPLOYMENT CHECKLIST")
    print("=" * 60)
    
    checklist = [
        "✓ All dependencies in requirements.txt",
        "✓ .gitignore file created",
        "✓ README.md updated",
        "✓ Data files committed (data/ folder)",
        "✓ No sensitive data (API keys) in code",
        "✓ Streamlit app works locally",
        "✓ Indian data generated successfully"
    ]
    
    for item in checklist:
        print(f"   {item}")
    
    print("\n" + "=" * 60)
    print("🎉 Ready for deployment!")
    print("=" * 60)
    print("Follow the manual steps above to complete your GitHub deployment.")
    print("Your Indian Meal Planning System will be live for everyone to use! 🇮🇳")

if __name__ == "__main__":
    main()
