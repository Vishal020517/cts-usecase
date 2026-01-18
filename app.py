from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, EmailStr
import joblib
import pandas as pd
from twilio.rest import Client
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from typing import Optional
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# -----------------------------
# LOAD MODEL & SCALER
# -----------------------------
model = joblib.load("best_risk_model.pkl")
scaler = joblib.load("scaler.pkl")

# -----------------------------
# FASTAPI APP
# -----------------------------
app = FastAPI(
    title="Home Care Risk Management System",
    description="Predicts patient risk level and sends alerts to caretakers",
    version="2.0"
)

# CORS middleware to allow frontend to communicate
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for frontend
app.mount("/static", StaticFiles(directory="static"), name="static")

# -----------------------------
# INPUT SCHEMAS
# -----------------------------
class PatientMetrics(BaseModel):
    # Patient Info
    patient_name: str
    age: int
    gender: int  # 0=Female, 1=Male
    chronic_conditions: int
    living_alone: int  # 0=No, 1=Yes
    
    # Vital Signs
    heart_rate: float
    oxygen_saturation: float
    systolic_bp: float
    diastolic_bp: float
    body_temperature: float
    
    # Activity & Lifestyle
    steps_today: float
    sleep_hours: float
    no_activity_hours: float
    medication_adherence: int  # 0=No, 1=Yes
    hydration_level: float  # 0-1 scale
    
    # Historical Data (7-day averages)
    avg_heart_rate_7d: float
    avg_steps_7d: float
    alerts_last_7d: int

class CaretakerInfo(BaseModel):
    name: str
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    relationship: str  # Doctor, Family, Friend, etc.

class RiskAssessmentRequest(BaseModel):
    patient: PatientMetrics
    caretakers: list[CaretakerInfo]

# -----------------------------
# UTILITY FUNCTIONS
# -----------------------------
def format_phone_number(phone: str) -> str:
    """Format phone number to E.164 format (required by Twilio)"""
    if not phone:
        return phone
    
    # Remove all spaces, dashes, and parentheses
    phone = phone.strip().replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
    
    # If already has +, return as is
    if phone.startswith('+'):
        return phone
    
    # If starts with country code without +, add it
    if phone.startswith('91') and len(phone) == 12:  # India with country code
        return '+' + phone
    if phone.startswith('1') and len(phone) == 11:  # USA/Canada with country code
        return '+' + phone
    
    # Otherwise, assume Indian number (10 digits) and add +91
    if len(phone) == 10:
        return '+91' + phone
    
    # If it's 11 digits starting with 1, assume US/Canada
    if len(phone) == 11 and phone.startswith('1'):
        return '+' + phone
    
    # Default: add + if looks like it has country code
    if len(phone) >= 10:
        return '+' + phone
    
    return phone

def send_sms_alert(phone: str, patient_name: str, risk_level: str, message_body: str):
    """Send SMS alert using Twilio"""
    try:
        # Get Twilio credentials from environment variables
        account_sid = os.getenv("TWILIO_ACCOUNT_SID")
        auth_token = os.getenv("TWILIO_AUTH_TOKEN")
        from_phone = os.getenv("TWILIO_PHONE_NUMBER")
        
        if not all([account_sid, auth_token, from_phone]):
            print("⚠️ Twilio credentials not configured. SMS not sent.")
            return {"status": "skipped", "reason": "Twilio not configured"}
        
        client = Client(account_sid, auth_token)
        
        message = client.messages.create(
            body=message_body,
            from_=from_phone,
            to=phone
        )
        
        return {"status": "sent", "sid": message.sid}
    except Exception as e:
        print(f"❌ SMS Error: {str(e)}")
        return {"status": "error", "message": str(e)}

def send_email_alert(email: str, patient_name: str, risk_level: str, patient_data: dict):
    """Send email alert using SMTP"""
    try:
        # Get email credentials from environment variables
        smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        smtp_port = int(os.getenv("SMTP_PORT", "587"))
        sender_email = os.getenv("SENDER_EMAIL")
        sender_password = os.getenv("SENDER_PASSWORD")
        
        if not all([sender_email, sender_password]):
            print("⚠️ Email credentials not configured. Email not sent.")
            return {"status": "skipped", "reason": "Email not configured"}
        
        # Create message
        msg = MIMEMultipart('alternative')
        msg['Subject'] = f"🚨 ALERT: {risk_level} Risk for {patient_name}"
        msg['From'] = sender_email
        msg['To'] = email
        
        # Create HTML body
        html = f"""
        <html>
          <body style="font-family: Arial, sans-serif; padding: 20px;">
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 20px; border-radius: 10px; color: white;">
              <h2>🏥 Home Care Risk Alert</h2>
            </div>
            <div style="padding: 20px; background: #f8f9fa; border-radius: 10px; margin-top: 20px;">
              <h3 style="color: {'#dc3545' if risk_level == 'HIGH' else '#ffc107' if risk_level == 'MEDIUM' else '#28a745'};">
                Risk Level: {risk_level}
              </h3>
              <p><strong>Patient:</strong> {patient_name}</p>
              <p><strong>Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
              
              <h4>Patient Vitals:</h4>
              <ul>
                <li>Age: {patient_data.get('age')} years</li>
                <li>Heart Rate: {patient_data.get('heart_rate')} bpm</li>
                <li>Blood Pressure: {patient_data.get('systolic_bp')}/{patient_data.get('diastolic_bp')} mmHg</li>
                <li>Oxygen Saturation: {patient_data.get('oxygen_saturation')}%</li>
                <li>Body Temperature: {patient_data.get('body_temperature')}°C</li>
                <li>Sleep Hours: {patient_data.get('sleep_hours')} hours</li>
                <li>Steps Today: {patient_data.get('steps_today')}</li>
              </ul>
              
              <p style="color: #666; margin-top: 20px;">
                {'⚠️ Immediate attention may be required.' if risk_level == 'HIGH' else 
                 '⚡ Monitor patient closely.' if risk_level == 'MEDIUM' else 
                 '✅ Patient condition is stable.'}
              </p>
            </div>
            <div style="margin-top: 20px; color: #666; font-size: 12px;">
              <p>This is an automated alert from the Home Care Risk Management System.</p>
            </div>
          </body>
        </html>
        """
        
        msg.attach(MIMEText(html, 'html'))
        
        # Send email
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.send_message(msg)
        
        return {"status": "sent"}
    except Exception as e:
        print(f"❌ Email Error: {str(e)}")
        return {"status": "error", "message": str(e)}

# -----------------------------
# API ENDPOINTS
# -----------------------------
@app.get("/", response_class=HTMLResponse)
async def serve_frontend():
    """Serve the main frontend page"""
    try:
        with open("static/index.html", "r") as f:
            return f.read()
    except:
        return "<h1>Frontend not found. Please ensure static/index.html exists.</h1>"

@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Home Care Risk Management System",
        "model_loaded": model is not None,
        "scaler_loaded": scaler is not None
    }

@app.post("/api/predict-risk")
def predict_risk_only(data: PatientMetrics):
    """Predict risk without sending alerts"""
    try:
        # Prepare data for model
        model_data = {
            "age": data.age,
            "gender": data.gender,
            "chronic_conditions": data.chronic_conditions,
            "living_alone": data.living_alone,
            "heart_rate": data.heart_rate,
            "oxygen_saturation": data.oxygen_saturation,
            "systolic_bp": data.systolic_bp,
            "diastolic_bp": data.diastolic_bp,
            "body_temperature": data.body_temperature,
            "steps_today": data.steps_today,
            "sleep_hours": data.sleep_hours,
            "no_activity_hours": data.no_activity_hours,
            "medication_adherence": data.medication_adherence,
            "hydration_level": data.hydration_level,
            "avg_heart_rate_7d": data.avg_heart_rate_7d,
            "avg_steps_7d": data.avg_steps_7d,
            "alerts_last_7d": data.alerts_last_7d
        }
        
        df = pd.DataFrame([model_data])
        df_scaled = scaler.transform(df)
        
        probs = model.predict_proba(df_scaled)[0]
        prediction = model.predict(df_scaled)[0]
        
        risk_map = {0: "LOW", 1: "MEDIUM", 2: "HIGH"}
        
        return {
            "patient_name": data.patient_name,
            "risk_level": risk_map[prediction],
            "probabilities": {
                "low": round(float(probs[0]), 3),
                "medium": round(float(probs[1]), 3),
                "high": round(float(probs[2]), 3)
            },
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")

@app.post("/api/assess-and-alert")
def assess_and_send_alerts(request: RiskAssessmentRequest):
    """Predict risk and send alerts to caretakers"""
    try:
        # Get risk prediction
        prediction_result = predict_risk_only(request.patient)
        risk_level = prediction_result["risk_level"]
        
        # Prepare alert message
        sms_message = f"""
🏥 Home Care Alert

Patient: {request.patient.patient_name}
Risk Level: {risk_level}

Vitals:
- Heart Rate: {request.patient.heart_rate} bpm
- BP: {request.patient.systolic_bp}/{request.patient.diastolic_bp}
- O2 Sat: {request.patient.oxygen_saturation}%
- Temp: {request.patient.body_temperature}°C

Time: {datetime.now().strftime('%Y-%m-%d %H:%M')}

{'⚠️ Immediate attention required!' if risk_level == 'HIGH' else 'Monitor closely.' if risk_level == 'MEDIUM' else 'Condition stable.'}
        """.strip()
        
        # Send alerts to all caretakers
        alert_results = []
        for caretaker in request.caretakers:
            caretaker_result = {
                "name": caretaker.name,
                "relationship": caretaker.relationship,
                "alerts": {}
            }
            
            # Send SMS if phone provided
            if caretaker.phone:
                # Format phone number to E.164 format
                formatted_phone = format_phone_number(caretaker.phone)
                sms_result = send_sms_alert(
                    formatted_phone,
                    request.patient.patient_name,
                    risk_level,
                    sms_message
                )
                caretaker_result["alerts"]["sms"] = sms_result
            
            # Send email if email provided
            if caretaker.email:
                email_result = send_email_alert(
                    caretaker.email,
                    request.patient.patient_name,
                    risk_level,
                    request.patient.dict()
                )
                caretaker_result["alerts"]["email"] = email_result
            
            alert_results.append(caretaker_result)
        
        return {
            "success": True,
            "prediction": prediction_result,
            "alerts_sent": alert_results,
            "message": f"Risk assessment completed. {len(alert_results)} caretaker(s) notified."
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Assessment error: {str(e)}")

# -----------------------------
# RUN SERVER
# -----------------------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
