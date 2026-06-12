import os
from app import create_app

app = create_app()

if __name__ == "__main__":
    # Ensure folders exist
    os.makedirs("static/qrcodes", exist_ok=True)
    os.makedirs("certificates", exist_ok=True)
    app.run(debug=True)