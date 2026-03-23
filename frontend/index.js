const API_URL = "http://localhost:5000";

// Function to generate and download JSON file
function generateJSONFile(data, filename) {
    const jsonStr = JSON.stringify(data, null, 2);
    const blob = new Blob([jsonStr], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
}

async function predictFailure() {
    const resultDiv = document.getElementById("result");
    
    // Show loading state
    resultDiv.innerHTML = "<p>Processing prediction...</p>";
    
    try {
        const data = {
            Type: document.getElementById("type").value,
            air_temp: parseFloat(document.getElementById("air_temp").value),
            process_temp: parseFloat(document.getElementById("process_temp").value),
            rotational_speed: parseFloat(document.getElementById("rot_speed").value),
            torque: parseFloat(document.getElementById("torque").value),
            tool_wear: parseFloat(document.getElementById("tool_wear").value)
        };

        // Generate JSON file with the data
        generateJSONFile(data, "failure_prediction_input.json");

        // Send data to backend
        const response = await fetch(`${API_URL}/predict_failure`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(data)
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const result = await response.json();
        
        if (result.success === false) {
            resultDiv.innerHTML = `<p style="color: #ff4444;">Error: ${result.error}</p>`;
            return;
        }

        // Display results in failure.html
        resultDiv.innerHTML = `
            <h3 style="color: #4caf50;">Prediction Result</h3>
            <p><b>Prediction:</b> <span style="color: ${result.failure_prediction === 'Failure' ? '#ff4444' : '#4caf50'}">${result.failure_prediction}</span></p>
            <p><b>AI Insights:</b></p>
            <p style="margin-top: 10px; line-height: 1.6;">${result.ai_message}</p>
        `;
    } catch (error) {
        resultDiv.innerHTML = `<p style="color: #ff4444;">Error: ${error.message}. Make sure the backend server is running on ${API_URL}</p>`;
    }
}

async function predictFailureType() {
    const resultDiv = document.getElementById("result2");
    
    // Show loading state
    resultDiv.innerHTML = "<p>Processing prediction...</p>";
    
    try {
        const data = {
            Type: document.getElementById("type2").value,
            air_temp: parseFloat(document.getElementById("air_temp2").value),
            process_temp: parseFloat(document.getElementById("process_temp2").value),
            rotational_speed: parseFloat(document.getElementById("rot_speed2").value),
            torque: parseFloat(document.getElementById("torque2").value),
            tool_wear: parseFloat(document.getElementById("tool_wear2").value)
        };

        // Generate JSON file with the data
        generateJSONFile(data, "failure_type_prediction_input.json");

        // Send data to backend
        const response = await fetch(`${API_URL}/predict_failure_type`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(data)
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const result = await response.json();
        
        if (result.success === false) {
            resultDiv.innerHTML = `<p style="color: #ff4444;">Error: ${result.error}</p>`;
            return;
        }

        // Display results in type.html
        resultDiv.innerHTML = `
            <h3 style="color: #4caf50;">Prediction Result</h3>
            <p><b>Failure Type:</b> <span style="color: #ff9800;">${result.failure_type_prediction}</span></p>
            <p><b>AI Insights:</b></p>
            <p style="margin-top: 10px; line-height: 1.6;">${result.ai_message}</p>
        `;
    } catch (error) {
        resultDiv.innerHTML = `<p style="color: #ff4444;">Error: ${error.message}. Make sure the backend server is running on ${API_URL}</p>`;
    }
}

// Correct event listeners
document.addEventListener("DOMContentLoaded", () => {

    const bf = document.getElementById("predictFailureBtn");
    if (bf) bf.addEventListener("click", predictFailure);

    const bft = document.getElementById("predictFailureTypeBtn");
    if (bft) bft.addEventListener("click", predictFailureType);

});
