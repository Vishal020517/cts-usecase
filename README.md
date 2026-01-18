# 🏥 Home Care Risk Management System

A comprehensive AI-powered system for assessing patient risk levels in home care settings. The system analyzes patient metrics using machine learning and automatically alerts caretakers via SMS and email.

## 📋 Features

- **Risk Assessment**: ML-powered prediction of patient risk levels (LOW, MEDIUM, HIGH)
- **Real-time Monitoring**: Track vital signs, activity levels, and historical data
- **Multi-Channel Alerts**: Automatic SMS and email notifications to caretakers
- **Modern UI**: Beautiful, responsive interface for easy data entry
- **Multiple Caretakers**: Support for notifying doctors, family members, and friends
- **Probability Analysis**: Detailed breakdown of risk probabilities

## 🎯 Patient Metrics Analyzed

### Basic Information
- Age, Gender
- Chronic conditions count
- Living situation (alone/with others)

### Vital Signs
- Heart rate (bpm)
- Oxygen saturation (%)
- Blood pressure (systolic/diastolic)
- Body temperature (°C)

### Activity & Lifestyle
- Daily step count
- Sleep hours
- Inactive hours
- Medication adherence
- Hydration levels

### Historical Data
- 7-day average heart rate
- 7-day average steps
- Alert count (last 7 days)

## 🚀 Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Environment Configuration

Create a `.env` file in the project root (optional for alerts):

```bash
# Twilio SMS Configuration (Optional)
TWILIO_ACCOUNT_SID=your_account_sid_here
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_PHONE_NUMBER=your_twilio_phone_number

# Email Configuration (Optional)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SENDER_EMAIL=your_email@gmail.com
SENDER_PASSWORD=your_app_password_here
```

**Note:** The system will work without these credentials, but SMS/email alerts will be skipped.

#### Setting up Twilio SMS (Optional)
1. Sign up at [twilio.com](https://www.twilio.com/try-twilio)
2. Get your Account SID and Auth Token from the console
3. Get a Twilio phone number
4. Add credentials to `.env` file

#### Setting up Gmail for Emails (Optional)
1. Enable 2-factor authentication on your Gmail account
2. Generate an App Password:
   - Go to Google Account → Security → 2-Step Verification → App Passwords
   - Generate a password for "Mail"
3. Use this app password in the `.env` file

### Step 3: Verify Model Files

Ensure these files exist in your project directory:
- `best_risk_model.pkl` - Trained ML model
- `scaler.pkl` - Feature scaler

If not, train the model first:

```bash
python train.py
```

### Step 4: Run the Application

```bash
python app.py
```

Or with uvicorn directly:

```bash
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

The application will be available at:
- **Frontend**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## 📱 Usage

### Web Interface

1. Open your browser and navigate to `http://localhost:8000`
2. Fill in the patient information form:
   - Basic patient details
   - Current vital signs
   - Activity and lifestyle metrics
   - 7-day historical averages
3. Add caretaker contacts (at least one required):
   - Name and relationship
   - Phone number (for SMS alerts)
   - Email address (for email alerts)
4. Click "Assess Risk & Send Alerts"
5. View the risk assessment results and alert status

### API Endpoints

#### 1. Predict Risk Only
```http
POST /api/predict-risk
Content-Type: application/json

{
  "patient_name": "John Doe",
  "age": 75,
  "gender": 1,
  "chronic_conditions": 2,
  "living_alone": 0,
  "heart_rate": 82.5,
  "oxygen_saturation": 97.5,
  "systolic_bp": 145.0,
  "diastolic_bp": 90.0,
  "body_temperature": 36.8,
  "steps_today": 3500,
  "sleep_hours": 7.0,
  "no_activity_hours": 5.0,
  "medication_adherence": 1,
  "hydration_level": 0.7,
  "avg_heart_rate_7d": 80.0,
  "avg_steps_7d": 3200,
  "alerts_last_7d": 1
}
```

#### 2. Assess Risk & Send Alerts
```http
POST /api/assess-and-alert
Content-Type: application/json

{
  "patient": {
    // ... same patient data as above
  },
  "caretakers": [
    {
      "name": "Dr. Smith",
      "relationship": "Doctor",
      "phone": "+1234567890",
      "email": "doctor@example.com"
    }
  ]
}
```

#### 3. Health Check
```http
GET /health
```

## 🎨 Frontend Features

- **Modern Gradient Design**: Beautiful purple gradient theme
- **Responsive Layout**: Works on desktop, tablet, and mobile
- **Real-time Validation**: Form validation for all inputs
- **Loading States**: Visual feedback during processing
- **Dynamic Caretaker Management**: Add/remove multiple caretakers
- **Animated Results**: Smooth transitions and animations
- **Color-coded Risk Levels**: 
  - 🟢 Green for LOW risk
  - 🟡 Yellow for MEDIUM risk
  - 🔴 Red for HIGH risk

## 🔧 Project Structure

```
cts/
├── app.py                          # Main FastAPI application
├── ml_api.py                       # Original ML API (can be removed)
├── train.py                        # Model training script
├── best_risk_model.pkl            # Trained model
├── scaler.pkl                     # Feature scaler
├── homecare_synthetic_data.csv    # Training data
├── requirements.txt               # Python dependencies
├── README.md                      # This file
├── .env                           # Environment variables (create this)
└── static/
    ├── index.html                 # Frontend interface
    ├── styles.css                 # Styling
    └── script.js                  # Frontend logic
```

## 📊 Model Information

- **Algorithm**: Gradient Boosting Classifier (best performing model)
- **Features**: 17 patient metrics
- **Output Classes**: 
  - 0 = LOW risk
  - 1 = MEDIUM risk
  - 2 = HIGH risk
- **Evaluation**: Optimized for HIGH risk detection (F1-score)

## 🔐 Security Notes

- Never commit `.env` file to version control
- Use environment variables for sensitive credentials
- For production, use HTTPS and proper authentication
- Implement rate limiting for API endpoints
- Sanitize all user inputs

## 🐛 Troubleshooting

### SMS/Email alerts not working
- Check that credentials are properly set in `.env` file
- Verify Twilio account has sufficient balance
- For Gmail, ensure you're using an App Password, not your regular password
- Check console logs for specific error messages

### Model not loading
- Ensure `best_risk_model.pkl` and `scaler.pkl` exist
- Run `python train.py` to regenerate models if needed

### Frontend not displaying
- Check that `static/` folder contains all three files (index.html, styles.css, script.js)
- Clear browser cache and reload
- Check browser console for JavaScript errors

### Port already in use
```bash
# Use a different port
uvicorn app:app --host 0.0.0.0 --port 8001
```

## 📈 Future Enhancements

- User authentication and authorization
- Patient history tracking and database integration
- Dashboard for monitoring multiple patients
- Advanced analytics and trend visualization
- Mobile app (iOS/Android)
- Integration with wearable devices
- Automated scheduled assessments
- WhatsApp alerts integration
- Multi-language support

## 🤝 Contributing

Feel free to submit issues, fork the repository, and create pull requests for any improvements.

## 📄 License

This project is for educational and demonstration purposes.

## 👨‍💻 Developer

Built with ❤️ for home care risk management

---

**Need Help?** Check the `/docs` endpoint for interactive API documentation when the server is running.
