# 🚀 Quick Start Guide

Get your Home Care Risk Management System up and running in 5 minutes!

## Option 1: Automated Setup (Recommended)

### Mac/Linux:
```bash
# Make the script executable and run it
chmod +x start.sh
./start.sh
```

### Windows:
```bash
# Install dependencies
pip install -r requirements.txt

# Run the application
python app.py
```

## Option 2: Manual Setup

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Verify Model Files
Make sure these files exist:
- `best_risk_model.pkl`
- `scaler.pkl`

If not, run:
```bash
python train.py
```

### Step 3: Configure Alerts (Optional)
Create a `.env` file:
```bash
TWILIO_ACCOUNT_SID=your_sid
TWILIO_AUTH_TOKEN=your_token
TWILIO_PHONE_NUMBER=+1234567890

SENDER_EMAIL=your_email@gmail.com
SENDER_PASSWORD=your_app_password
```

**Note:** System works without these! Alerts will just be skipped.

### Step 4: Start the Server
```bash
python app.py
```

## 🎯 Access the System

Once running:
- **Frontend**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## ✅ Test the System

In a new terminal:
```bash
pip install requests
python test_system.py
```

## 📝 How to Use

1. Open http://localhost:8000 in your browser
2. Fill in patient information:
   - Basic details (name, age, gender, etc.)
   - Vital signs (heart rate, BP, temperature, etc.)
   - Activity data (steps, sleep, medication)
   - 7-day averages
3. Add caretaker contacts:
   - At least one contact required
   - Provide phone for SMS or email for email alerts
4. Click "Assess Risk & Send Alerts"
5. View results and alert status

## 🎨 Example Patient Data

For testing, you can use:
- **Age**: 75
- **Gender**: Male (1)
- **Chronic Conditions**: 2
- **Living Alone**: No (0)
- **Heart Rate**: 85 bpm
- **O2 Saturation**: 96.5%
- **BP**: 150/95 mmHg
- **Temperature**: 37.2°C
- **Steps**: 2500
- **Sleep**: 6.5 hours
- **Inactive**: 8 hours
- **Medication**: Following (1)
- **Hydration**: 0.6
- **7d Avg HR**: 82
- **7d Avg Steps**: 2300
- **7d Alerts**: 2

## 🔧 Troubleshooting

### Port Already in Use
```bash
# Use different port
uvicorn app:app --host 0.0.0.0 --port 8001
```

### Module Not Found Errors
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### SMS/Email Not Sending
- Check `.env` file has correct credentials
- Verify Twilio account balance
- For Gmail, use App Password not regular password
- Check console for error messages

## 📱 API Usage Example

### Using cURL:
```bash
curl -X POST "http://localhost:8000/api/predict-risk" \
  -H "Content-Type: application/json" \
  -d '{
    "patient_name": "John Doe",
    "age": 75,
    "gender": 1,
    "chronic_conditions": 2,
    "living_alone": 0,
    "heart_rate": 85.0,
    "oxygen_saturation": 96.5,
    "systolic_bp": 150.0,
    "diastolic_bp": 95.0,
    "body_temperature": 37.2,
    "steps_today": 2500.0,
    "sleep_hours": 6.5,
    "no_activity_hours": 8.0,
    "medication_adherence": 1,
    "hydration_level": 0.6,
    "avg_heart_rate_7d": 82.0,
    "avg_steps_7d": 2300.0,
    "alerts_last_7d": 2
  }'
```

### Using Python:
```python
import requests

response = requests.post(
    "http://localhost:8000/api/predict-risk",
    json={
        "patient_name": "John Doe",
        "age": 75,
        # ... other fields
    }
)

print(response.json())
```

## 🎉 You're Ready!

Your Home Care Risk Management System is now running. Start assessing patient risk levels and keeping caretakers informed!

For more details, see the full [README.md](README.md)
