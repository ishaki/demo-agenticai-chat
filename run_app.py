"""
Launch script for PR Agent Chainlit application.
Run this file to start the chat interface.
"""

import os
import sys
from pathlib import Path

# Check Python version early
if sys.version_info >= (3, 14):
    print("[ERROR] Python 3.14+ is not supported!")
    print(f"   Your version: Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
    print("")
    print("This project requires Python 3.10 - 3.13 because:")
    print("  - Python 3.14 is still in pre-release (alpha/beta)")
    print("  - Dependencies (anyio, chainlit, starlette) are not compatible with 3.14 yet")
    print("")
    print("Please install Python 3.13 or 3.12 and recreate your virtual environment:")
    print("  python3.13 -m venv venv")
    print("  venv\\Scripts\\activate")
    print("  pip install -r requirements.txt")
    print("")
    sys.exit(1)

if sys.version_info < (3, 10):
    print("[ERROR] Python 3.10 or higher is required!")
    print(f"   Your version: Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
    print("")
    print("Please upgrade to Python 3.10, 3.11, 3.12, or 3.13")
    print("")
    sys.exit(1)

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Check environment setup
def check_environment():
    """Verify required environment variables are set."""
    required_vars = ["LLM_PROVIDER", "DB_SERVER", "DB_NAME"]

    # Check if .env exists
    env_file = project_root / ".env"
    if not env_file.exists():
        print("[ERROR] .env file not found!")
        print(f"   Please copy .env.template to .env and configure it.")
        print(f"   Expected location: {env_file}")
        return False

    # Load .env
    from dotenv import load_dotenv
    load_dotenv()

    # Check required variables
    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)

    # Check for API key
    llm_provider = os.getenv("LLM_PROVIDER", "openai")
    if llm_provider == "openai" and not os.getenv("OPENAI_API_KEY"):
        missing_vars.append("OPENAI_API_KEY")
    elif llm_provider == "anthropic" and not os.getenv("ANTHROPIC_API_KEY"):
        missing_vars.append("ANTHROPIC_API_KEY")

    if missing_vars:
        print("[ERROR] Missing required environment variables:")
        for var in missing_vars:
            print(f"   - {var}")
        print(f"\n   Please configure these in your .env file.")
        return False

    print("[OK] Environment configuration OK")
    return True


def check_database():
    """Test database connectivity."""
    try:
        from src.database.connection import db_manager
        if db_manager.test_connection():
            print("[OK] Database connection OK")
            return True
        else:
            print("[ERROR] Database connection failed!")
            print("   Please check your database configuration in .env")
            return False
    except Exception as e:
        print(f"[ERROR] Database connection error: {e}")
        return False


def main():
    """Main entry point."""
    # Set UTF-8 encoding for Windows console
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding='utf-8')

    print("=" * 60)
    print("PR Agent - Starting Application")
    print("=" * 60)
    print()

    # Check environment
    if not check_environment():
        sys.exit(1)

    # Check database
    if not check_database():
        sys.exit(1)

    print()
    print("=" * 60)
    print("Launching Chainlit UI...")
    print("=" * 60)
    print()
    
    # Get host and port from environment variables, with defaults
    host = os.getenv("CHAINLIT_HOST", "0.0.0.0")  # Default to 0.0.0.0 to allow external connections
    port = os.getenv("CHAINLIT_PORT", "8000")     # Default to port 8000
    
    print(f"Server will listen on: http://{host}:{port}")
    print("The application will open in your browser.")
    print("Press Ctrl+C to stop the server.")
    print()

    # Launch Chainlit with host and port configuration
    os.system(f"chainlit run ui/app.py -w --host {host} --port {port}")


if __name__ == "__main__":
    main()
