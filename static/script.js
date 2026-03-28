document.addEventListener('DOMContentLoaded', () => {
    
    // --- Navigation Logic ---
    const navLinks = document.querySelectorAll('.nav-item');
    const sections = document.querySelectorAll('.page-view');

    navLinks.forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            navLinks.forEach(l => l.classList.remove('active'));
            link.classList.add('active');

            const targetId = link.getAttribute('data-target');
            sections.forEach(sec => {
                if (sec.id === targetId) {
                    sec.classList.remove('hidden');
                    sec.classList.add('active');
                } else {
                    sec.classList.add('hidden');
                    sec.classList.remove('active');
                }
            });
        });
    });

    // Helper to animate numbers updating
    function animateValue(obj, newValue, formattingFunc = val => val) {
        if (!obj) return;
        const currentText = obj.textContent;
        const newText = formattingFunc(newValue);
        if (currentText !== newText) {
            obj.classList.remove('update-glow');
            void obj.offsetWidth; // Trigger reflow
            obj.innerHTML = newText;
            obj.classList.add('update-glow');
            setTimeout(() => obj.classList.remove('update-glow'), 500);
        }
    }

    let previousFeedIds = new Set();

    // --- Dashboard Data Fetch ---
    async function loadDashboardMetrics() {
        const apiStatusText = document.getElementById('api-status');
        const apiStatusDot = document.querySelector('.status-dot');

        try {
            const response = await fetch('/api/dashboard_metrics');
            if (!response.ok) throw new Error("API Error");
            
            const data = await response.json();
            
            // Core Metrics with Animation Check
            animateValue(document.getElementById('val-total'), data.metrics.total_readings, v => v.toLocaleString());
            animateValue(document.getElementById('val-fault-rate'), data.metrics.fault_rate, v => v + '%');
            animateValue(document.getElementById('val-faults'), data.metrics.faults, v => v.toLocaleString() + ' faults');
            
            // Avg Cons requires HTML wrapping
            const avgConsSpan = document.getElementById('val-avg-cons');
            const targetAvgHTML = `${data.metrics.avg_consumption} <span class="unit">kWh</span>`;
            if (avgConsSpan.innerHTML !== targetAvgHTML) {
                avgConsSpan.innerHTML = targetAvgHTML;
                avgConsSpan.classList.add('update-glow');
                setTimeout(() => avgConsSpan.classList.remove('update-glow'), 500);
            }

            animateValue(document.getElementById('val-anomalies'), data.metrics.anomalies, v => v.toLocaleString());

            // Populate Top Users
            const usersList = document.getElementById('users-list');
            let usersHTML = '';
            data.top_users.forEach(u => {
                usersHTML += `
                    <div class="list-item">
                        <span class="list-item-title">Node ${u.user_id}</span>
                        <span class="list-item-value">${u.total} kWh</span>
                    </div>
                `;
            });
            if (usersList.innerHTML !== usersHTML) usersList.innerHTML = usersHTML;

            // Populate Live Telemetry Feed
            const tbody = document.getElementById('telemetry-body');
            let currentFeedIds = new Set();
            
            // Build the new rows and track which ones are genuinely new
            let tableHTML = '';
            data.recent_feed.forEach(row => {
                const isNew = !previousFeedIds.has(row.id) && previousFeedIds.size > 0;
                currentFeedIds.add(row.id);
                
                const statusBadge = row.fault === 1 
                                    ? '<span class="badge fault">Fault</span>' 
                                    : '<span class="badge normal">Normal</span>';
                
                tableHTML += `
                    <tr class="${isNew ? 'new-row' : ''}">
                        <td class="text-muted">${row.time}</td>
                        <td class="font-medium">#${row.user_id}</td>
                        <td class="text-right">${row.consumption}</td>
                        <td class="text-right">${row.voltage}</td>
                        <td class="text-right">${row.current}</td>
                        <td>${statusBadge}</td>
                    </tr>
                `;
            });
            
            tbody.innerHTML = tableHTML;
            previousFeedIds = currentFeedIds;

            apiStatusText.textContent = "Online - Syncing";
            apiStatusDot.className = "status-dot healthy";

        } catch (error) {
            console.error('Failed to fetch metrics:', error);
            apiStatusText.textContent = "Disconnected";
            apiStatusDot.className = "status-dot error";
        }
    }

    // Load metrics immediately, then interval
    loadDashboardMetrics();
    setInterval(loadDashboardMetrics, 5000);


    // --- Predictor Logic ---
    const consSlider = document.getElementById('cons-slider');
    const voltSlider = document.getElementById('volt-slider');
    const currSlider = document.getElementById('curr-slider');
    
    // Live update slider text
    [consSlider, voltSlider, currSlider].forEach(slider => {
        slider.addEventListener('input', (e) => {
            document.getElementById(e.target.id.split('-')[0] + '-val').textContent = parseFloat(e.target.value).toFixed(1);
        });
    });

    const btnPredict = document.getElementById('btn-predict');
    btnPredict.addEventListener('click', async () => {
        // UI Loading State
        const rBox = document.getElementById('result-box');
        rBox.innerHTML = `
            <div class="result-placeholder">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="text-primary" style="animation: spin .8s linear infinite;"><path d="M21 12a9 9 0 1 1-6.219-8.56"/></svg>
                <p style="margin-top: 10px; color: var(--primary);">Analyzing telemetry thresholds...</p>
            </div>
            <style>@keyframes spin { 100% { transform: rotate(360deg); } }</style>
        `;

        try {
            const body = {
                consumption: parseFloat(consSlider.value),
                voltage: parseFloat(voltSlider.value),
                current: parseFloat(currSlider.value)
            };

            const response = await fetch('/api/predict', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(body)
            });

            if (!response.ok) throw new Error("Prediction API Error");

            const data = await response.json();
            
            // Timeout to briefly show loading state for satisfying UX
            setTimeout(() => {
                if (data.prediction === 0) {
                    // Normal
                    rBox.innerHTML = `
                        <div class="result-box normal">
                            <div class="result-header">
                                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" class="text-success"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"></path><polyline points="22 4 12 14.01 9 11.01" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"></polyline></svg>
                                <span class="result-title">Grid Optimal</span>
                            </div>
                            <p class="result-desc">Parameters are within established safety margins. No systemic anomalies detected for the analyzed telemetry stretch.</p>
                            
                            <div class="confidence-meter">
                                <div class="confidence-fill" style="width: ${data.confidence}%"></div>
                            </div>
                            <div class="confidence-text">AI Confidence Model Prediction: ${data.confidence}%</div>
                        </div>
                    `;
                } else {
                    // Fault
                    rBox.innerHTML = `
                        <div class="result-box fault">
                            <div class="result-header">
                                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="text-danger"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"></path><line x1="12" y1="9" x2="12" y2="13"></line><line x1="12" y1="17" x2="12.01" y2="17"></line></svg>
                                <span class="result-title">Critical Anomaly Predicted</span>
                            </div>
                            <p class="result-desc">Immediate threshold breach anticipated based on current load, voltage, and draw heuristics. Recommend isolated load shedding.</p>
                            
                            <div class="confidence-meter">
                                <div class="confidence-fill" style="width: ${data.confidence}%"></div>
                            </div>
                            <div class="confidence-text">AI Confidence Model Prediction: ${data.confidence}%</div>
                        </div>
                    `;
                }
            }, 600); // Slight delay for satisfying UX

        } catch (error) {
            console.error('Prediction failed:', error);
            rBox.innerHTML = `
                <div class="result-placeholder">
                    <p class="text-danger">Failed to execute intelligence query.</p>
                </div>
            `;
        }
    });
});
