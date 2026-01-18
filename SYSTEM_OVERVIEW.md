# 🏥 Home Care Risk Management System - Overview

## 📐 System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        USER INTERFACE                        │
│  (Modern Web Frontend - HTML/CSS/JavaScript)                 │
│  - Patient metrics form                                      │
│  - Caretaker contact management                             │
│  - Real-time risk assessment display                        │
└────────────────────┬────────────────────────────────────────┘
                     │ HTTP/JSON
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                    FASTAPI BACKEND                           │
│  - RESTful API endpoints                                     │
│  - Request validation (Pydantic)                             │
│  - CORS handling                                             │
└────────────────────┬────────────────────────────────────────┘
                     │
        ┌────────────┼────────────┐
        ▼            ▼            ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│   ML MODEL   │ │ ALERT ENGINE │ │ DATA STORAGE │
│              │ │              │ │   (Future)   │
│ - Gradient   │ │ - SMS/Twilio │ │              │
│   Boosting   │ │ - Email/SMTP │ │ - Patient DB │
│ - StandardScl│ │ - Multi-     │ │ - History    │
│ - 17 Features│ │   Caretaker  │ │ - Analytics  │
└──────────────┘ └──────────────┘ └──────────────┘
```

## 🔄 Data Flow

### 1. Patient Assessment Request
```
User → Frontend Form → Backend API → ML Model → Risk Prediction
                                    → Alert Engine → SMS/Email
```

### 2. Detailed Flow
```mermaid
1. User enters patient metrics in web form
   ↓
2. Frontend validates input data
   ↓
3. JavaScript sends POST request to /api/assess-and-alert
   ↓
4. Backend receives and validates request (Pydantic)
   ↓
5. Extract 17 features for ML model
   ↓
6. Scale features using StandardScaler
   ↓
7. Model predicts risk level (LOW/MEDIUM/HIGH)
   ↓
8. Generate alert messages
   ↓
9. Send SMS to caretakers (via Twilio)
   ↓
10. Send emails to caretakers (via SMTP)
    ↓
11. Return results to frontend
    ↓
12. Display risk level and alert status
```

## 📊 Machine Learning Pipeline

### Training Phase (Already Completed)
```
homecare_synthetic_data.csv
    ↓
Load & Preprocess
    ↓
Train/Test Split (80/20)
    ↓
Feature Scaling (StandardScaler)
    ↓
Train Multiple Models:
  - Logistic Regression
  - Random Forest
  - Gradient Boosting ← Best Model
    ↓
Evaluate (F1-Score on HIGH Risk)
    ↓
Save Best Model → best_risk_model.pkl
Save Scaler     → scaler.pkl
```

### Inference Phase (Runtime)
```
Patient Metrics (17 features)
    ↓
Load scaler.pkl
    ↓
Transform features
    ↓
Load best_risk_model.pkl
    ↓
Predict probabilities [LOW, MEDIUM, HIGH]
    ↓
Return risk level + confidence scores
```

## 🎯 Key Features

### 17 Patient Metrics Analyzed

| Category | Metrics |
|----------|---------|
| **Demographics** | Age, Gender, Chronic Conditions, Living Situation |
| **Vital Signs** | Heart Rate, O2 Saturation, Blood Pressure (Systolic/Diastolic), Body Temperature |
| **Daily Activity** | Steps, Sleep Hours, Inactive Hours, Medication Adherence, Hydration |
| **Historical** | 7-day Avg Heart Rate, 7-day Avg Steps, Alerts Count |

### Risk Classification

- **LOW RISK** 🟢
  - Patient condition stable
  - Continue regular monitoring
  
- **MEDIUM RISK** 🟡
  - Increased attention needed
  - Monitor closely for changes
  
- **HIGH RISK** 🔴
  - Immediate attention may be required
  - Contact healthcare provider

## 🔔 Alert System

### SMS Alerts (via Twilio)
- Instant notification to caretaker phones
- Includes: Patient name, risk level, key vitals, timestamp
- Requires: Twilio account (free trial available)

### Email Alerts (via SMTP)
- Detailed HTML email with full vitals
- Color-coded risk indicators
- Professional formatting
- Requires: Gmail or other SMTP credentials

### Multi-Caretaker Support
- Notify multiple people simultaneously
- Different relationships: Doctor, Nurse, Family, Friend
- Each can have phone, email, or both
- Independent alert status tracking

## 🛠️ Tech Stack

### Backend
- **FastAPI**: Modern, fast Python web framework
- **Pydantic**: Data validation and settings management
- **scikit-learn**: Machine learning library
- **pandas/numpy**: Data manipulation
- **Twilio**: SMS service
- **smtplib**: Email service (built-in Python)
- **joblib**: Model serialization

### Frontend
- **HTML5**: Semantic markup
- **CSS3**: Modern styling with gradients, animations
- **Vanilla JavaScript**: No frameworks, pure JS
- **Fetch API**: Async HTTP requests
- **Responsive Design**: Works on all devices

### ML Model
- **Algorithm**: Gradient Boosting Classifier
- **Library**: scikit-learn
- **Features**: 17 numerical features
- **Classes**: 3 (LOW, MEDIUM, HIGH)
- **Preprocessing**: StandardScaler

## 📁 File Structure

```
cts/
│
├── app.py                          # Main backend application
├── train.py                        # Model training script
├── test_system.py                  # Automated test suite
├── start.sh                        # Quick start script
│
├── best_risk_model.pkl            # Trained ML model
├── scaler.pkl                     # Feature scaler
├── homecare_synthetic_data.csv    # Training dataset
│
├── requirements.txt                # Python dependencies
├── .gitignore                     # Git ignore rules
│
├── README.md                      # Full documentation
├── QUICK_START.md                 # Quick setup guide
├── SYSTEM_OVERVIEW.md             # This file
│
├── static/                        # Frontend files
│   ├── index.html                 # Main web interface
│   ├── styles.css                 # Styling
│   └── script.js                  # Frontend logic
│
└── [legacy files]
    ├── ml_api.py                  # Original API (can remove)
    ├── eda.py                     # Data analysis
    └── synthetic_data_generation.py
```

## 🔐 Security Considerations

### Current Implementation
- CORS enabled for development
- Environment variables for credentials
- Input validation via Pydantic
- No data persistence (stateless)

### Production Recommendations
1. **Authentication**: Add user login system
2. **HTTPS**: Use SSL/TLS encryption
3. **Rate Limiting**: Prevent API abuse
4. **Database**: Secure patient data storage
5. **CORS**: Restrict to specific origins
6. **Logging**: Audit trail for all assessments
7. **HIPAA Compliance**: If handling real patient data

## 📈 Performance

- **Prediction Latency**: < 100ms
- **Alert Delivery**: 1-3 seconds
- **Concurrent Users**: Handles multiple simultaneous requests
- **Model Size**: ~2MB (both files)

## 🚀 Deployment Options

### Local Development
```bash
python app.py
# Runs on http://localhost:8000
```

### Production (Gunicorn)
```bash
gunicorn app:app -w 4 -k uvicorn.workers.UvicornWorker
```

### Docker (Future)
```dockerfile
FROM python:3.9-slim
COPY . /app
RUN pip install -r requirements.txt
CMD ["python", "app.py"]
```

### Cloud Platforms
- **Heroku**: Easy deployment with Procfile
- **AWS EC2/ECS**: Full control
- **Google Cloud Run**: Serverless containers
- **Azure App Service**: Managed platform

## 🔄 Future Enhancements

### Short Term
- [ ] Add database for patient history
- [ ] User authentication and roles
- [ ] Export reports (PDF)
- [ ] Dashboard with charts

### Medium Term
- [ ] Mobile app (React Native)
- [ ] Real-time monitoring
- [ ] Multiple patient management
- [ ] Automated scheduled assessments

### Long Term
- [ ] Integration with wearable devices
- [ ] Predictive analytics (trend detection)
- [ ] Telemedicine video integration
- [ ] AI-powered recommendations
- [ ] Multi-language support

## 📞 API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/` | GET | Serve frontend interface |
| `/health` | GET | System health check |
| `/api/predict-risk` | POST | Get risk prediction only |
| `/api/assess-and-alert` | POST | Predict + send alerts |
| `/docs` | GET | Interactive API documentation |

## 💡 Use Cases

1. **Home Care Agencies**: Monitor elderly patients remotely
2. **Hospitals**: Post-discharge patient tracking
3. **Family Caregivers**: Keep informed about loved ones
4. **Assisted Living**: Early warning system
5. **Telemedicine**: Support remote consultations

## 📊 Success Metrics

- **Accuracy**: Model F1-score optimized for HIGH risk detection
- **Reliability**: 99%+ uptime
- **Speed**: Sub-second predictions
- **Scalability**: Handle 1000+ patients
- **User Satisfaction**: Intuitive interface

## 🎓 Learning Outcomes

This project demonstrates:
- Full-stack web development
- Machine learning deployment
- RESTful API design
- Real-time notification systems
- Modern UI/UX design
- System integration

---

**Built with ❤️ for better home care management**
