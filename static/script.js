// static/script.js

document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('forecast-form');
    const periodsInput = document.getElementById('periods');
    const generateButton = document.getElementById('generate-button');
    const statusMessage = document.getElementById('status-message');
    const resultsSection = document.getElementById('results');
    const tableBody = document.querySelector('#forecast-table tbody');
    const forecastSummary = document.getElementById('forecast-summary');

    // Function to show a message (success or error)
    const showMessage = (message, type = 'info') => {
        statusMessage.textContent = message;
        statusMessage.className = type; // Use CSS for styling (e.g., .error, .success)
        statusMessage.classList.remove('hidden');
    };

    // Handle form submission
    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        const periods = parseInt(periodsInput.value);
        if (periods < 30 || periods > 730) {
            showMessage("Please select a forecast horizon between 30 and 730 days.", "error");
            return;
        }

        // Reset display
        resultsSection.classList.add('hidden');
        tableBody.innerHTML = '';
        showMessage("Generating forecast...", "info");
        generateButton.disabled = true;

        try {
            const response = await fetch('/api/forecast', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ periods: periods }),
            });

            const result = await response.json();

            if (!response.ok) {
                // Handle API errors (e.g., 400 Bad Request, 500 Internal Server Error)
                throw new Error(result.detail || "An unknown API error occurred.");
            }

            showMessage("Forecast Complete! Data displayed below.", "success");
            displayForecast(result.data, periods);

        } catch (error) {
            showMessage(`Error: ${error.message}`, "error");
            console.error('Forecast Error:', error);
        } finally {
            generateButton.disabled = false;
        }
    });

    // Function to populate the HTML table with forecast data
    const displayForecast = (data, periods) => {
        // Only show the last 10 predictions (as in the original Streamlit code)
        const displayData = data.slice(-10);

        tableBody.innerHTML = ''; // Clear previous data

        displayData.forEach(item => {
            const row = tableBody.insertRow();
            row.insertCell().textContent = item.Date;
            row.insertCell().textContent = item.PredictedCrimeCount;
            // Round bounds to two decimal places for display
            row.insertCell().textContent = parseFloat(item.LowerBound).toFixed(2);
            row.insertCell().textContent = parseFloat(item.UpperBound).toFixed(2);
        });

        forecastSummary.textContent = `Displaying the last ${displayData.length} days of the ${periods}-day forecast.`;
        resultsSection.classList.remove('hidden');
    };
});