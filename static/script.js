// ==========================================
// HOME CARE RISK MANAGEMENT - FRONTEND JS
// ==========================================

let caretakerCount = 1;

// ==========================================
// INITIALIZE
// ==========================================
document.addEventListener('DOMContentLoaded', function() {
    // Check API health on load
    checkAPIHealth();
    
    // Setup event listeners
    document.getElementById('assessmentForm').addEventListener('submit', handleFormSubmit);
    document.getElementById('addCaretaker').addEventListener('click', addCaretaker);
    
    // Setup remove caretaker for initial caretaker (will be added dynamically for others)
    setupRemoveButtons();
});

// ==========================================
// API HEALTH CHECK
// ==========================================
async function checkAPIHealth() {
    try {
        const response = await fetch('/health');
        const data = await response.json();
        
        if (data.status === 'healthy') {
            updateHealthStatus(true, 'System Active');
        } else {
            updateHealthStatus(false, 'System Error');
        }
    } catch (error) {
        console.error('Health check failed:', error);
        updateHealthStatus(false, 'Connection Error');
    }
}

function updateHealthStatus(healthy, message) {
    const statusElement = document.getElementById('healthStatus');
    const dot = statusElement.querySelector('.status-dot');
    const text = statusElement.querySelector('span:last-child');
    
    if (healthy) {
        statusElement.style.background = '#f0fdf4';
        statusElement.style.color = '#10b981';
        dot.style.background = '#10b981';
    } else {
        statusElement.style.background = '#fee2e2';
        statusElement.style.color = '#ef4444';
        dot.style.background = '#ef4444';
    }
    
    text.textContent = message;
}

// ==========================================
// CARETAKER MANAGEMENT
// ==========================================
function addCaretaker() {
    caretakerCount++;
    const container = document.getElementById('caretakersContainer');
    
    const caretakerCard = document.createElement('div');
    caretakerCard.className = 'caretaker-card';
    caretakerCard.setAttribute('data-caretaker-index', caretakerCount - 1);
    
    caretakerCard.innerHTML = `
        <div class="caretaker-header">
            <h4>Caretaker ${caretakerCount}</h4>
            <button type="button" class="remove-caretaker" onclick="removeCaretaker(this)">
                × Remove
            </button>
        </div>
        <div class="form-grid">
            <div class="form-group">
                <label>Caretaker Name *</label>
                <input type="text" class="caretaker-name" required placeholder="Name">
            </div>
            <div class="form-group">
                <label>Relationship *</label>
                <select class="caretaker-relationship" required>
                    <option value="">Select...</option>
                    <option value="Doctor">Doctor</option>
                    <option value="Nurse">Nurse</option>
                    <option value="Family">Family Member</option>
                    <option value="Friend">Friend</option>
                    <option value="Other">Other</option>
                </select>
            </div>
            <div class="form-group">
                <label>Phone Number</label>
                <input type="tel" class="caretaker-phone" placeholder="+1234567890">
            </div>
            <div class="form-group">
                <label>Email</label>
                <input type="email" class="caretaker-email" placeholder="email@example.com">
            </div>
        </div>
    `;
    
    container.appendChild(caretakerCard);
}

function removeCaretaker(button) {
    const card = button.closest('.caretaker-card');
    card.remove();
    
    // Renumber remaining caretakers
    const cards = document.querySelectorAll('.caretaker-card');
    cards.forEach((card, index) => {
        const header = card.querySelector('.caretaker-header h4');
        header.textContent = `Caretaker ${index + 1}`;
    });
    
    caretakerCount = cards.length;
}

function setupRemoveButtons() {
    // This ensures remove buttons work for dynamically added elements
    document.addEventListener('click', function(e) {
        if (e.target.classList.contains('remove-caretaker')) {
            removeCaretaker(e.target);
        }
    });
}

// ==========================================
// FORM SUBMISSION
// ==========================================
async function handleFormSubmit(e) {
    e.preventDefault();
    
    // Get form data
    const patientData = getPatientData();
    const caretakers = getCaretakerData();
    
    // Validate caretakers
    if (caretakers.length === 0) {
        alert('Please add at least one caretaker contact.');
        return;
    }
    
    // Check if at least one caretaker has contact info
    const hasContact = caretakers.some(c => c.phone || c.email);
    if (!hasContact) {
        alert('Please provide at least one phone number or email for caretaker alerts.');
        return;
    }
    
    // Show loading state
    setLoadingState(true);
    
    try {
        // Send request to API
        const response = await fetch('/api/assess-and-alert', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                patient: patientData,
                caretakers: caretakers
            })
        });
        
        if (!response.ok) {
            throw new Error(`API Error: ${response.status}`);
        }
        
        const result = await response.json();
        
        // Display results
        displayResults(result);
        
        // Scroll to results
        document.getElementById('resultsCard').scrollIntoView({ 
            behavior: 'smooth', 
            block: 'start' 
        });
        
    } catch (error) {
        console.error('Assessment failed:', error);
        alert('Failed to complete risk assessment. Please check the console for details.');
    } finally {
        setLoadingState(false);
    }
}

// ==========================================
// DATA COLLECTION
// ==========================================
function getPatientData() {
    return {
        patient_name: document.getElementById('patientName').value,
        age: parseInt(document.getElementById('age').value),
        gender: parseInt(document.getElementById('gender').value),
        chronic_conditions: parseInt(document.getElementById('chronicConditions').value),
        living_alone: parseInt(document.getElementById('livingAlone').value),
        
        heart_rate: parseFloat(document.getElementById('heartRate').value),
        oxygen_saturation: parseFloat(document.getElementById('oxygenSaturation').value),
        systolic_bp: parseFloat(document.getElementById('systolicBp').value),
        diastolic_bp: parseFloat(document.getElementById('diastolicBp').value),
        body_temperature: parseFloat(document.getElementById('bodyTemperature').value),
        
        steps_today: parseFloat(document.getElementById('stepsToday').value),
        sleep_hours: parseFloat(document.getElementById('sleepHours').value),
        no_activity_hours: parseFloat(document.getElementById('noActivityHours').value),
        medication_adherence: parseInt(document.getElementById('medicationAdherence').value),
        hydration_level: parseFloat(document.getElementById('hydrationLevel').value),
        
        avg_heart_rate_7d: parseFloat(document.getElementById('avgHeartRate7d').value),
        avg_steps_7d: parseFloat(document.getElementById('avgSteps7d').value),
        alerts_last_7d: parseInt(document.getElementById('alertsLast7d').value)
    };
}

function getCaretakerData() {
    const caretakers = [];
    const cards = document.querySelectorAll('.caretaker-card');
    
    cards.forEach(card => {
        const name = card.querySelector('.caretaker-name').value;
        const relationship = card.querySelector('.caretaker-relationship').value;
        const phone = card.querySelector('.caretaker-phone').value;
        const email = card.querySelector('.caretaker-email').value;
        
        if (name && relationship) {
            caretakers.push({
                name: name,
                relationship: relationship,
                phone: phone || null,
                email: email || null
            });
        }
    });
    
    return caretakers;
}

// ==========================================
// UI STATE MANAGEMENT
// ==========================================
function setLoadingState(loading) {
    const btn = document.getElementById('submitBtn');
    const btnText = document.getElementById('btnText');
    const btnLoader = document.getElementById('btnLoader');
    
    if (loading) {
        btn.disabled = true;
        btnText.style.display = 'none';
        btnLoader.style.display = 'block';
    } else {
        btn.disabled = false;
        btnText.style.display = 'block';
        btnLoader.style.display = 'none';
    }
}

// ==========================================
// RESULTS DISPLAY
// ==========================================
function displayResults(result) {
    const resultsCard = document.getElementById('resultsCard');
    const resultsContent = document.getElementById('resultsContent');
    
    const prediction = result.prediction;
    const riskLevel = prediction.risk_level;
    const probs = prediction.probabilities;
    
    // Get risk icon and message
    const riskInfo = getRiskInfo(riskLevel);
    
    // Build HTML
    let html = `
        <div style="text-align: center;">
            <div class="risk-badge ${riskLevel.toLowerCase()}">
                <span style="font-size: 32px;">${riskInfo.icon}</span>
                <span>${riskLevel} RISK</span>
            </div>
            <p style="color: #6b7280; font-size: 16px; margin-bottom: 24px;">
                ${riskInfo.message}
            </p>
        </div>
        
        <div class="probabilities">
            <div class="probability-item low">
                <div class="label">Low Risk</div>
                <div class="value">${(probs.low * 100).toFixed(1)}%</div>
            </div>
            <div class="probability-item medium">
                <div class="label">Medium Risk</div>
                <div class="value">${(probs.medium * 100).toFixed(1)}%</div>
            </div>
            <div class="probability-item high">
                <div class="label">High Risk</div>
                <div class="value">${(probs.high * 100).toFixed(1)}%</div>
            </div>
        </div>
        
        <div style="background: #f9fafb; padding: 16px; border-radius: 12px; margin-top: 24px;">
            <p style="margin-bottom: 8px;">
                <strong>Patient:</strong> ${prediction.patient_name}
            </p>
            <p style="color: #6b7280; font-size: 14px;">
                <strong>Assessment Time:</strong> ${new Date(prediction.timestamp).toLocaleString()}
            </p>
        </div>
    `;
    
    // Add alerts section
    if (result.alerts_sent && result.alerts_sent.length > 0) {
        html += `
            <div class="alerts-section">
                <h3>📨 Alerts Sent to Caretakers</h3>
        `;
        
        result.alerts_sent.forEach(alert => {
            html += `
                <div class="alert-item">
                    <div class="name">${alert.name}</div>
                    <div class="relationship">${alert.relationship}</div>
                    <div>
            `;
            
            // SMS status
            if (alert.alerts.sms) {
                const status = alert.alerts.sms.status;
                const statusClass = status === 'sent' ? 'success' : status === 'error' ? 'error' : 'skipped';
                const statusText = status === 'sent' ? '✓ SMS Sent' : status === 'error' ? '✗ SMS Failed' : '○ SMS Skipped';
                html += `<span class="alert-status ${statusClass}">${statusText}</span>`;
            }
            
            // Email status
            if (alert.alerts.email) {
                const status = alert.alerts.email.status;
                const statusClass = status === 'sent' ? 'success' : status === 'error' ? 'error' : 'skipped';
                const statusText = status === 'sent' ? '✓ Email Sent' : status === 'error' ? '✗ Email Failed' : '○ Email Skipped';
                html += `<span class="alert-status ${statusClass}">${statusText}</span>`;
            }
            
            html += `
                    </div>
                </div>
            `;
        });
        
        html += `</div>`;
    }
    
    resultsContent.innerHTML = html;
    resultsCard.style.display = 'block';
}

function getRiskInfo(riskLevel) {
    const info = {
        'LOW': {
            icon: '✅',
            message: 'Patient condition is stable. Continue regular monitoring.'
        },
        'MEDIUM': {
            icon: '⚡',
            message: 'Increased monitoring recommended. Watch for changes in condition.'
        },
        'HIGH': {
            icon: '🚨',
            message: 'Immediate attention may be required. Contact healthcare provider.'
        }
    };
    
    return info[riskLevel] || info['MEDIUM'];
}
