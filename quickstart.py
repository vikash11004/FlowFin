from pathlib import Path
import subprocess
import sys

if __name__ == "__main__":
    app = Path(__file__).with_name("ui_app.py")
    sys.exit(subprocess.call([sys.executable, "-m", "streamlit", "run", str(app), *sys.argv[1:]]))
