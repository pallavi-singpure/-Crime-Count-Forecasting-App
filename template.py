import os
from pathlib import Path

# --- Content for app.py (FastAPI Backend) ---
APP_PY_CONTENT = ""

# --- Content for templates/index.html (Jinja2 Template) ---
INDEX_HTML_CONTENT = ""

# --- Content for static/style.css (CSS Stylesheet) ---
STYLE_CSS_CONTENT = ""


def create_files():
    """Creates the necessary directories and completely empty files for the FastAPI application."""

    files_to_create = [
        ("app.py", APP_PY_CONTENT),
        ("templates/index.html", INDEX_HTML_CONTENT),
        ("static/style.css", STYLE_CSS_CONTENT),
    ]

    print("Starting file structure creation...")

    # Create directories
    Path("templates").mkdir(exist_ok=True)
    Path("static").mkdir(exist_ok=True)
    print("Created 'templates/' and 'static/' directories.")

    for filepath, content in files_to_create:
        try:
            full_path = Path(filepath)
            with open(full_path, "w", encoding="utf-8") as f:
                f.write(content.strip())
            print(f"Successfully created empty file: {filepath}")
        except Exception as e:
            print(f"Error creating {filepath}: {e}")

    print("\nFile structure generation complete.")
    print("----------------------------------------------------------")
    print("NEXT STEPS:")
    print("1. Populate the created files with your application logic.")
    print("2. Install necessary libraries (e.g., pip install fastapi uvicorn jinja2).")
    print("3. Run the server: uvicorn app:app --reload")
    print("----------------------------------------------------------")


if __name__ == "__main__":
    create_files()
