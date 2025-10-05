import streamlit as st
import joblib
import pandas as pd
from prophet import Prophet
from prophet.plot import plot_plotly
import plotly.express as px
import os

# Define the filename for the saved Prophet model
MODEL_FILENAME = 'prophet_crime_model.pkl'

# --- Configuration ---
st.set_page_config(
    page_title="Crime Rate Forecasting with Prophet",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --- Caching the Model Load ---
# Use Streamlit's cache to load the large model file only once
@st.cache_resource
def load_model():
    """Loads the Prophet model from the specified .pkl file."""
    if not os.path.exists(MODEL_FILENAME):
        st.error(f"Model file not found! Please ensure '{MODEL_FILENAME}' is in the application directory.")
        return None

    try:
        # joblib handles Prophet models reliably
        model = joblib.load(MODEL_FILENAME)
        return model
    except Exception as e:
        st.error(f"Error loading the model: {e}")
        st.info("Ensure you are using the correct library (joblib/pickle) and Prophet is installed.")
        return None


# --- Main Application Logic ---
def main():
    st.title("🚨 Daily Crime Count Forecasting App")
    st.markdown("Forecast future daily crime counts using a pre-trained **Prophet** model.")

    # 1. Load the model
    model = load_model()

    if model is None:
        return  # Stop execution if model loading failed

    st.sidebar.header("Forecasting Controls")

    # 2. User Input for Forecast Horizon
    periods = st.sidebar.slider(
        "Select Forecast Horizon (Days)",
        min_value=30,
        max_value=365 * 2,  # Up to 2 years
        value=90,
        step=30
    )

    # 3. Generate Forecast Button
    if st.sidebar.button("Generate Forecast", type="primary"):
        st.subheader(f"Forecasting {periods} Days into the Future")
        st.spinner("Generating forecast...")

        # Create future dates DataFrame
        future_df = model.make_future_dataframe(periods=periods)

        # NOTE: If you used 'add_regressor' during training, you MUST
        # supply those columns in 'future_df' before calling predict.
        # Since we don't know the future values of any regressors,
        # we assume a simple Prophet model was trained for this deployment.

        # Generate predictions
        forecast = model.predict(future_df)

        st.success("Forecast Complete!")

        # --- Visualizations ---

        # Plot 1: Main Forecast Plot (using Plotly for interactivity)
        st.markdown("### 📈 Interactive Forecast Plot")
        fig1 = plot_plotly(model, forecast)
        st.plotly_chart(fig1, use_container_width=True)

        # Plot 2: Forecast Components (Trend, Seasonality)
        st.markdown("### ⚙️ Forecast Components Breakdown")
        fig2 = model.plot_components(forecast)
        st.pyplot(fig2)

        # --- Data Output ---
        st.markdown("### 📊 Raw Forecast Data (Last 10 Predictions)")
        # Display the predicted values (yhat) and confidence intervals
        forecast_display = forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].tail(periods)
        forecast_display.columns = ['Date', 'Predicted Crime Count', 'Lower Bound (80%)', 'Upper Bound (80%)']

        # Round the predictions to whole numbers for crime count
        forecast_display['Predicted Crime Count'] = forecast_display['Predicted Crime Count'].round().astype(int)

        st.dataframe(forecast_display, use_container_width=True)

        # Download button for the raw data
        @st.cache_data
        def convert_df(df):
            # Cache the conversion to prevent computation on every rerun
            return df.to_csv(index=False).encode('utf-8')

        csv = convert_df(forecast_display)
        st.download_button(
            label="Download Forecast Data as CSV",
            data=csv,
            file_name='crime_forecast_output.csv',
            mime='text/csv',
        )


if __name__ == "__main__":
    main()
