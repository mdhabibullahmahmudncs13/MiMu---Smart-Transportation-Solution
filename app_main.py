import sys, os
# Add the mobile-app directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), "mobile-app"))

# Import the main function from the original Flet app
from main import main

if __name__ == "__main__":
    main()
