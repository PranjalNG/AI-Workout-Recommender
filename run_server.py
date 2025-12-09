import uvicorn
import sys
from pathlib import Path

# Add the project root directory to Python path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

if __name__ == "__main__":
    # Run the backend server from backend/main.py
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=True) 