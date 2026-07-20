import sys
from google.adk.cli import main as adk_main

def main():
    if len(sys.argv) >= 2 and sys.argv[1] == "web":
        # Check if the user already provided a directory argument
        # adk web takes [AGENTS_DIR] as the last argument
        has_dir = False
        for arg in sys.argv[2:]:
            if not arg.startswith("-"):
                has_dir = True
                break
        if not has_dir:
            sys.argv.append("apps")
            print("[ADK] Redirecting to use 'apps' directory...")
    
    adk_main()

if __name__ == "__main__":
    main()
