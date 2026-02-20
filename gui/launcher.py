# launcher.py
import os
import sys
import subprocess

def main():
    """Launcher for the IDS GUI"""
    print("="*50)
    print("Secure IDS Controller - Launcher")
    print("="*50)
    
    # Check if dashboard.py exists
    if not os.path.exists("dashboard.py"):
        print("Error: dashboard.py not found in current directory!")
        print(f"Current directory: {os.getcwd()}")
        input("Press Enter to exit...")
        return
    
    # Run the dashboard
    try:
        subprocess.run([sys.executable, "dashboard.py"])
    except KeyboardInterrupt:
        print("\nShutting down...")
    except Exception as e:
        print(f"Error: {e}")
        input("Press Enter to exit...")

if __name__ == "__main__":
    main()