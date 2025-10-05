# app.py (FastAPI Backend)

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
import joblib
from prophet import Prophet
import pandas as pd
import os
import json
import numpy as np

# --- Configuration ---
MODEL_FILENAME = 'prophet_crime_model.pkl'

# Initialize FastAPI app
app = FastAPI(
    title="Crime Rate Forecasting API",
    description="A service to forecast crime rates using a pre-trained Prophet model.",
    version="1.0.0"
)

# Mount the static directory to serve HTML, CSS, and JS files
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


# --- Model Loading (In-memory, singleton) ---
def load_model():
    """Loads the Prophet model from the specified .pkl file."""
    if not os.path.exists(MODEL_FILENAME):
        # Log this error and return None, or raise an exception
        print(f"ERROR: Model file not found! Please ensure '{MODEL_FILENAME}' is in the application directory.")
        return None

    try:
        # joblib handles Prophet models reliably
        model = joblib.load(MODEL_FILENAME)
        return model
    except Exception as e:
        print(f"ERROR loading the model: {e}")
        return None


# Load the model when the application starts
try:
    prophet_model = load_model()
    if prophet_model is None:
        raise RuntimeError("Failed to load Prophet model.")
except RuntimeError as e:
    print(e)
    # The API will still run, but the forecasting endpoint will fail gracefully.


# Pydantic model for the request body
class ForecastRequest(BaseModel):
    periods: int = 90  # Number of days to forecast


# Pydantic model for the response data structure
class ForecastResponse(BaseModel):
    data: list
    message: str


# Helper function to convert forecast to JSON-serializable list
def process_forecast_data(forecast: pd.DataFrame) -> list:
    """Extracts and formats the forecast data for the API response."""
    forecast_display = forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']]

    # Convert columns for better JSON/JS handling
    forecast_display['ds'] = forecast_display['ds'].dt.strftime('%Y-%m-%d')
    # Round and convert to standard Python float/int for JSON
    forecast_display['yhat'] = forecast_display['yhat'].round().astype(int)

    # Rename columns for clarity in the frontend
    forecast_display.columns = ['Date', 'PredictedCrimeCount', 'LowerBound', 'UpperBound']

    # Convert to a list of dictionaries (records)
    return forecast_display.to_dict('records')


# --- API Endpoints ---

@app.get("/", response_class=HTMLResponse)
async def serve_frontend(request: Request):
    """Serves the main HTML page for the frontend application."""
    # This assumes you have a 'templates' directory with 'index.html' inside.
    return templates.TemplateResponse("index.html", {"request": request, "title": "Crime Rate Forecast"})


@app.post("/api/forecast", response_model=ForecastResponse)
async def generate_forecast(request: ForecastRequest):
    """
    Generates a crime count forecast for the specified number of days.
    """
    if prophet_model is None:
        raise HTTPException(
            status_code=503,
            detail="Forecasting service unavailable: Model file could not be loaded."
        )

    periods = request.periods

    if not (30 <= periods <= 365 * 2):
        raise HTTPException(
            status_code=400,
            detail="Periods must be between 30 and 730 days (2 years)."
        )

    try:
        # Create future dates DataFrame
        future_df = prophet_model.make_future_dataframe(periods=periods)

        # Generate predictions
        forecast = prophet_model.predict(future_df)

        # Process and return only the predicted data for the specified periods
        forecast_data = process_forecast_data(forecast.tail(periods))

        return ForecastResponse(
            data=forecast_data,
            message=f"Forecast generated for {periods} days."
        )

    except Exception as e:
        print(f"Error during forecast generation: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"An internal error occurred during forecasting: {str(e)}"
        )

# How to run:
# 1. Create a 'static' folder and a 'templates' folder.
# 2. Place index.html in the 'templates' folder.
# 3. Ensure your 'prophet_crime_model.pkl' is in the same directory as 'app.py'.
# 4. Install dependencies: pip install fastapi uvicorn python-multipart joblib pandas prophet jinja2
# 5. Run the server: uvicorn app:app --reload