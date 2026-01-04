import os
import sys
import time
import subprocess
import threading
import uvicorn
from dotenv import load_dotenv

# Set loop policy for Windows to avoid selector errors
if sys.platform == 'win32':
    import asyncio
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

def check_environment():
    """Fast check of environment and dependencies."""
    print("🔍 Checking environment...")
    
    # 1. Check .env
    if not os.path.exists(".env"):
        print("❌ [.env] file missing!")
        return False
    load_dotenv()
    
    # 2. Check API Key
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        print("❌ [GEMINI_API_KEY] missing in .env!")
        return False
    print("✅ Environment ok.")
    return True

def run_tests_delayed():
    """Wait for server to start then run tests."""
    print("⏳ Waiting 5s for server to start before testing...")
    time.sleep(5)
    print("🚀 Running API tests...")
    result = subprocess.run([sys.executable, "test_api.py"], capture_output=False)
    if result.returncode == 0:
        print("✅ Tests passed!")
    else:
        print("❌ Tests failed!")

def main():
    if not check_environment():
        sys.exit(1)
        
    # Check arguments
    run_tests = "--test" in sys.argv
    port = 8001 # Force 8001 to match frontend
    
    if run_tests:
        # Start test thread
        thread = threading.Thread(target=run_tests_delayed)
        thread.daemon = True
        thread.start()
        
    print(f"🚀 Starting Verification Server on port {port}...")
    print(f"📝 Usage: python run.py [--test]")
    
    # Import app here to avoid slow startup for just environment checks
    try:
        from main import app
        uvicorn.run(app, host="0.0.0.0", port=port, log_level="info")
    except Exception as e:
        print(f"❌ Server crashed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
