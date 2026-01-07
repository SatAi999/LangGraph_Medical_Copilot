"""
Setup and Installation Script
==============================

Run this script to set up the Clinical Decision Co-Pilot.
"""

import subprocess
import sys
import os
from pathlib import Path
import platform


def print_header(text):
    """Print formatted header."""
    print(f"\n{'=' * 70}")
    print(f"  {text}")
    print(f"{'=' * 70}\n")


def run_command(command, description):
    """Run a command and print status."""
    print(f"📦 {description}...")
    try:
        if isinstance(command, list):
            subprocess.run(command, check=True)
        else:
            subprocess.run(command, shell=True, check=True)
        print(f"✓ {description} - SUCCESS\n")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} - FAILED")
        print(f"Error: {e}\n")
        return False


def check_python_version():
    """Check Python version."""
    print_header("Checking Python Version")
    version = sys.version_info
    print(f"Python version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major >= 3 and version.minor >= 10:
        print("✓ Python version is compatible (3.10+)\n")
        return True
    else:
        print("❌ Python 3.10 or higher is required")
        print("Please upgrade Python and try again.\n")
        return False


def check_ollama():
    """Check if Ollama is installed and running."""
    print_header("Checking Ollama Installation")
    
    # Check if ollama command exists
    try:
        result = subprocess.run(
            ["ollama", "list"],
            capture_output=True,
            text=True,
            timeout=5
        )
        print("✓ Ollama is installed and running")
        print("\nInstalled models:")
        print(result.stdout)
        return True
    except FileNotFoundError:
        print("❌ Ollama is not installed")
        print("\nPlease install Ollama:")
        print("  - Visit: https://ollama.ai")
        print("  - Or run: curl -fsSL https://ollama.ai/install.sh | sh")
        return False
    except subprocess.TimeoutExpired:
        print("⚠️  Ollama command timed out")
        print("Make sure Ollama service is running: ollama serve")
        return False
    except Exception as e:
        print(f"⚠️  Could not check Ollama: {e}")
        return False


def create_venv():
    """Create virtual environment."""
    print_header("Creating Virtual Environment")
    
    venv_path = Path("venv")
    if venv_path.exists():
        print("Virtual environment already exists")
        response = input("Recreate it? (y/n): ").lower()
        if response != 'y':
            print("Skipping virtual environment creation\n")
            return True
        
        print("Removing existing virtual environment...")
        import shutil
        shutil.rmtree(venv_path)
    
    return run_command(
        [sys.executable, "-m", "venv", "venv"],
        "Creating virtual environment"
    )


def get_pip_command():
    """Get the pip command for the current platform."""
    if platform.system() == "Windows":
        return str(Path("venv") / "Scripts" / "pip")
    else:
        return str(Path("venv") / "bin" / "pip")


def install_dependencies():
    """Install Python dependencies."""
    print_header("Installing Dependencies")
    
    pip_cmd = get_pip_command()
    
    # Upgrade pip
    if not run_command(
        [pip_cmd, "install", "--upgrade", "pip"],
        "Upgrading pip"
    ):
        return False
    
    # Install requirements
    if not run_command(
        [pip_cmd, "install", "-r", "requirements.txt"],
        "Installing requirements"
    ):
        return False
    
    return True


def setup_env_file():
    """Setup environment file."""
    print_header("Setting Up Environment File")
    
    env_path = Path(".env")
    env_example_path = Path(".env.example")
    
    if env_path.exists():
        print(".env file already exists")
        response = input("Overwrite it? (y/n): ").lower()
        if response != 'y':
            print("Keeping existing .env file\n")
            return True
    
    if env_example_path.exists():
        import shutil
        shutil.copy(env_example_path, env_path)
        print("✓ Created .env from .env.example")
        print("\nYou can edit .env to customize settings")
        print("Default settings work for local Ollama installation\n")
        return True
    else:
        print("❌ .env.example not found")
        return False


def pull_llm_model():
    """Pull recommended LLM model."""
    print_header("Downloading LLM Model")
    
    print("Recommended model: llama3.1:8b")
    print("This will download ~4.7GB")
    
    response = input("\nPull llama3.1:8b now? (y/n): ").lower()
    if response != 'y':
        print("Skipping model download")
        print("You can pull it later: ollama pull llama3.1:8b\n")
        return True
    
    return run_command(
        ["ollama", "pull", "llama3.1:8b"],
        "Pulling llama3.1:8b model"
    )


def run_test():
    """Run a quick test."""
    print_header("Running Quick Test")
    
    print("This will run the test suite...")
    response = input("Run tests? (y/n): ").lower()
    if response != 'y':
        print("Skipping tests\n")
        return True
    
    pip_cmd = get_pip_command()
    
    # Install pytest if not already installed
    run_command(
        [pip_cmd, "install", "pytest"],
        "Installing pytest"
    )
    
    # Run tests
    return run_command(
        [str(Path("venv") / "bin" / "python" if platform.system() != "Windows" else Path("venv") / "Scripts" / "python"), "-m", "pytest", "tests/", "-v"],
        "Running tests"
    )


def print_next_steps():
    """Print next steps."""
    print_header("Setup Complete!")
    
    if platform.system() == "Windows":
        activate_cmd = "venv\\Scripts\\activate"
        python_cmd = "venv\\Scripts\\python"
    else:
        activate_cmd = "source venv/bin/activate"
        python_cmd = "venv/bin/python"
    
    print(f"""
✓ Setup completed successfully!

Next Steps:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. Activate the virtual environment:
   {activate_cmd}

2. Start Ollama (if not running):
   ollama serve

3. Run the application:
   
   📱 Streamlit UI (Recommended):
   streamlit run app.py
   
   💻 CLI:
   python src/main.py
   
   🧪 Example Cases:
   python examples/example_cases.py --all

4. Read the documentation:
   - README.md       - Project overview
   - QUICKSTART.md   - Quick start guide
   - USAGE.md        - Detailed usage
   - ARCHITECTURE.md - Technical details

Need Help?
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
- Check QUICKSTART.md for troubleshooting
- Review USAGE.md for detailed instructions
- Run example cases to verify setup

⚠️  REMEMBER: This is an educational demonstration tool.
   Always consult healthcare professionals for medical advice.

Happy exploring! 🏥
""")


def main():
    """Main setup workflow."""
    print("""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║     🏥 LangGraph Clinical Decision Co-Pilot Setup 🏥        ║
║                                                              ║
║        Production-Grade Medical Reasoning Agent             ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
""")
    
    print("This script will help you set up the Clinical Decision Co-Pilot.\n")
    print("⚠️  This is an EDUCATIONAL demonstration tool, not a medical device.\n")
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Check Ollama
    ollama_available = check_ollama()
    if not ollama_available:
        print("\n⚠️  Ollama is required but not available.")
        print("You can continue setup, but the application won't work until Ollama is installed.\n")
        response = input("Continue anyway? (y/n): ").lower()
        if response != 'y':
            print("Setup cancelled. Please install Ollama and try again.")
            sys.exit(1)
    
    # Create virtual environment
    if not create_venv():
        print("\n❌ Failed to create virtual environment")
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        print("\n❌ Failed to install dependencies")
        sys.exit(1)
    
    # Setup environment file
    if not setup_env_file():
        print("\n⚠️  Could not setup .env file, but continuing...")
    
    # Pull LLM model
    if ollama_available:
        pull_llm_model()
    
    # Run tests
    # run_test()  # Optional
    
    # Print next steps
    print_next_steps()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nSetup interrupted by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Setup failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
