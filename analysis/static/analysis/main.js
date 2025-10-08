function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}




// Global object to store all our data
const analysisData = {
    runs: [] // An array to hold the data for each run
};

// A list of colors for the plots
const PLOT_COLORS = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b'];

document.getElementById('orc-form').addEventListener('submit', async function(e) {
    e.preventDefault();

    const form = e.target;
    const formData = new FormData(form);
    
    const submitButton = form.querySelector('button');
    const spinner = document.getElementById('spinner');
    const errorDiv = document.getElementById('error-message');

    // Start of dynamic feedback
    spinner.style.display = 'block';
    submitButton.disabled = true;
    submitButton.textContent = 'Analyzing...';
    errorDiv.style.display = 'none';

    try {
        const response = await fetch('/api/analyze/', {
            method: 'POST',
            body: formData,
        });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.error || 'Analysis failed');
        }

        const data = await response.json();
        handleNewAnalysis(data);

    } catch (error) {
        errorDiv.textContent = 'Error: ' + error.message;
        errorDiv.style.display = 'block';
    } finally {
        // Restore the UI after completion
        spinner.style.display = 'none';
        submitButton.disabled = false;
        submitButton.textContent = 'Analyze';
        form.reset(); // Clear the form for the next run
    }
});

function handleNewAnalysis(newData) {
    analysisData.runs.push(newData);
    updateDashboard();
}

function updateDashboard() {
    const summariesContainer = document.getElementById('summaries-container');
    summariesContainer.innerHTML = ''; // Clear previous summaries

    // Create Summary Cards for each run
    analysisData.runs.forEach((run, index) => {
        const color = PLOT_COLORS[index % PLOT_COLORS.length];
        const card = document.createElement('div');
        card.style.borderTop = `4px solid ${color}`; // Use top border for accent
        card.style.padding = '15px';
        card.style.flex = '1 1 300px';

        card.innerHTML = `
            <h3 style="margin-top:0; color:${color};">${run.run_name}</h3>
            <p><strong>Avg. Thermal Efficiency:</strong> ${(run.summary.avg_thermal_efficiency * 100).toFixed(2)} %</p>
            <p><strong>Avg. Net Work (kW):</strong> ${run.summary.avg_net_work_output.toFixed(2)}</p>
            <p><strong>Carnot Efficiency:</strong> ${(run.summary.carnot_efficiency * 100).toFixed(2)} %</p>
            <div style="margin-top: 15px; padding-top: 10px; border-top: 1px solid #dee2e6;">
                <strong>Download Report:</strong>
                <a href="/export/excel/${run.run_id}/" style="text-decoration: none;">Excel</a>
            </div>
        `;

        if (run.optimization) {
            const opt_div = document.createElement('div');
            opt_div.style.marginTop = '15px';
            opt_div.style.paddingTop = '15px';
            opt_div.style.borderTop = '1px solid #dee2e6';
            
            opt_div.innerHTML = `
                <h4 style="margin:0 0 10px 0; color:#28a745;">🧠 Optimal Settings Found:</h4>
                <p><strong>Predicted Max Efficiency:</strong> ${(run.optimization.predicted_max_efficiency * 100).toFixed(2)} %</p>
                <p><strong>Optimal Evap. Temp:</strong> ${run.optimization.optimal_T_evaporator.toFixed(1)} °C</p>
                <p><strong>Optimal Evap. Pressure:</strong> ${run.optimization.optimal_P_evaporator.toFixed(1)} kPa</p>
            `;
            card.appendChild(opt_div);
        }

        summariesContainer.appendChild(card);
    });

    if (analysisData.runs.length > 0) {
        document.getElementById('export-card').style.display = 'block';
    }

    updatePlots();
}

function updatePlots() {
    // --- Plot 1: Efficiency vs. Evaporator Temperature ---
    const traces1 = analysisData.runs.map((run, index) => ({
        x: run.plots.efficiency_vs_T_evap.x_data,
        y: run.plots.efficiency_vs_T_evap.y_data,
        name: run.run_name,
        mode: 'lines+markers',
        type: 'scatter',
        marker: { color: PLOT_COLORS[index % PLOT_COLORS.length] }
    }));
    const layout1 = { 
        title: 'Efficiency vs. Evaporator Temperature', 
        xaxis: { title: 'Evaporator Temperature (°C)' }, 
        yaxis: { title: 'Thermal Efficiency', tickformat: '.2%' } 
    };
    Plotly.newPlot('plot1', traces1, layout1);
    
    // --- Plot 2: Efficiency vs. Condenser Pressure ---
    const traces2 = analysisData.runs.map((run, index) => ({
        x: run.plots.efficiency_vs_P_cond.x_data,
        y: run.plots.efficiency_vs_P_cond.y_data,
        name: run.run_name,
        mode: 'lines+markers',
        type: 'scatter',
        marker: { color: PLOT_COLORS[index % PLOT_COLORS.length] }
    }));
    const layout2 = { 
        title: 'Efficiency vs. Condenser Pressure', 
        xaxis: { title: 'Condenser Pressure (kPa)' }, 
        yaxis: { title: 'Thermal Efficiency', tickformat: '.2%' } 
    };
    Plotly.newPlot('plot2', traces2, layout2);
    
    // --- Plot 3: Efficiency vs. Mass Flow Rate ---
    const traces3 = analysisData.runs.map((run, index) => ({
        x: run.plots.efficiency_vs_mass_flow.x_data,
        y: run.plots.efficiency_vs_mass_flow.y_data,
        name: run.run_name,
        mode: 'lines+markers',
        type: 'scatter',
        marker: { color: PLOT_COLORS[index % PLOT_COLORS.length] }
    }));
    const layout3 = { 
        title: 'Efficiency vs. Mass Flow Rate', 
        xaxis: { title: 'Mass Flow Rate (kg/s)' }, 
        yaxis: { title: 'Thermal Efficiency', tickformat: '.2%' } 
    };
    Plotly.newPlot('plot3', traces3, layout3);

    // --- Plot 4: T-s Diagram ---
    const tsPlotDiv = document.getElementById('ts-plot');
    if (analysisData.runs.length > 0 && analysisData.runs[0].plots.ts_diagram_data) {
        const tsData = analysisData.runs[0].plots.ts_diagram_data;
        const liquidDome = { x: tsData.s_liquid, y: tsData.temps, mode: 'lines', name: 'Sat. Liquid', line: { color: '#aaaaaa', dash: 'dot' } };
        const vaporDome = { x: tsData.s_vapor, y: tsData.temps, mode: 'lines', name: 'Sat. Vapor', line: { color: '#aaaaaa', dash: 'dot' } };
        
        const cycleTraces = analysisData.runs.map((run, index) => ({
            x: run.plots.ts_diagram_data.cycle_s,
            y: run.plots.ts_diagram_data.cycle_T,
            mode: 'lines+markers',
            name: `${run.run_name} Cycle`,
            line: { color: PLOT_COLORS[index % PLOT_COLORS.length] }
        }));
        
        const layout = { title: 'T-s Diagram', xaxis: { title: 'Entropy (s) [J/kg·K]' }, yaxis: { title: 'Temperature (T) [°C]' } };
        Plotly.newPlot('ts-plot', [liquidDome, vaporDome, ...cycleTraces], layout);
        tsPlotDiv.style.display = 'block';
    } else {
        tsPlotDiv.style.display = 'none';
    }
}

// --- START: ADD THIS ENTIRE BLOCK FOR PDF DOWNLOAD ---
document.getElementById('download-pdf-btn').addEventListener('click', async () => {
    console.log("Download PDF button clicked.");

    if (analysisData.runs.length === 0) {
        alert("Please analyze at least one run before exporting.");
        return;
    }

    const btn = document.getElementById('download-pdf-btn');
    const spinner = document.getElementById('pdf-spinner');
    btn.disabled = true;
    spinner.style.display = 'inline-block';

    try {
        const images = {};
        const imagePromises = [];

        const checkedBoxes = document.querySelectorAll('.plot-checkbox:checked');
        console.log(`Found ${checkedBoxes.length} plots to include.`);

        if (checkedBoxes.length === 0) {
            alert("Please select at least one plot to include in the PDF.");
            throw new Error("No plots selected.");
        }

        checkedBoxes.forEach(checkbox => {
            const plotId = checkbox.dataset.plotId;
            const plotTitle = checkbox.dataset.plotTitle;
            const plotDiv = document.getElementById(plotId);
            
            if (plotDiv) {
                console.log(`Generating image for: ${plotTitle} (ID: ${plotId})`);
                const promise = Plotly.toImage(plotDiv, { format: 'png', height: 450, width: 700 })
                    .then(dataUrl => {
                        images[plotTitle] = dataUrl;
                    });
                imagePromises.push(promise);
            } else {
                console.error(`Error: Could not find plot element with ID: ${plotId}`);
            }
        });

        await Promise.all(imagePromises);
        console.log("All images generated successfully.");

        const latestRunId = analysisData.runs[analysisData.runs.length - 1].run_id;
        console.log(`Sending data for Run ID: ${latestRunId} to the server.`);
        
        const response = await fetch('/export/pdf/', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' ,'X-CSRFToken': getCookie('csrftoken') 
            }
            ,
            body: JSON.stringify({
                run_id: latestRunId,
                images: images
            })
        });

        if (!response.ok) {
            const errorText = await response.text();
            throw new Error(`PDF generation failed on the server: ${errorText}`);
        }

        console.log("PDF received from server. Triggering download.");
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.style.display = 'none';
        a.href = url;
        a.download = `orc_report_${latestRunId}_with_plots.pdf`;
        document.body.appendChild(a);
        a.click();
        
        window.URL.revokeObjectURL(url);
        a.remove();

    } catch (error) {
        console.error('Error creating PDF:', error);
        alert(`Could not generate PDF. Please check the developer console (F12) for more details.`);
    } finally {
        btn.disabled = false;
        spinner.style.display = 'none';
    }
});
// --- END: ADD THIS ENTIRE BLOCK ---