"""Application entry point.

Run the development server with:

    python run.py

The Flask app can also be started with the Flask CLI:

    flask --app run:app run --debug
"""
from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
