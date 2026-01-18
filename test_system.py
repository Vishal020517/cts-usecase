"""
Test script for Home Care Risk Management System
Run this after starting the server to verify everything works
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health check endpoint"""
    print("🔍 Testing health endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print("✅ Health check passed")
            print(f"   Response: {response.json()}")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check failed: {str(e)}")
        return False

def test_prediction():
    """Test risk prediction endpoint"""
    print("\n🔍 Testing prediction endpoint...")
    
    # Sample patient data
    patient_data = {
        "patient_name": "Test Patient",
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
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/predict-risk",
            json=patient_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Prediction test passed")
            print(f"   Patient: {result['patient_name']}")
            print(f"   Risk Level: {result['risk_level']}")
            print(f"   Probabilities:")
            print(f"     - Low: {result['probabilities']['low']*100:.1f}%")
            print(f"     - Medium: {result['probabilities']['medium']*100:.1f}%")
            print(f"     - High: {result['probabilities']['high']*100:.1f}%")
            return True
        else:
            print(f"❌ Prediction test failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Prediction test failed: {str(e)}")
        return False

def test_alert_system():
    """Test full assessment with alerts"""
    print("\n🔍 Testing alert system...")
    
    request_data = {
        "patient": {
            "patient_name": "Test Patient",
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
        },
        "caretakers": [
            {
                "name": "Dr. Test",
                "relationship": "Doctor",
                "phone": "+1234567890",
                "email": "test@example.com"
            }
        ]
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/assess-and-alert",
            json=request_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Alert system test passed")
            print(f"   Risk Level: {result['prediction']['risk_level']}")
            print(f"   Caretakers notified: {len(result['alerts_sent'])}")
            for alert in result['alerts_sent']:
                print(f"     - {alert['name']} ({alert['relationship']})")
                if 'sms' in alert['alerts']:
                    print(f"       SMS: {alert['alerts']['sms']['status']}")
                if 'email' in alert['alerts']:
                    print(f"       Email: {alert['alerts']['email']['status']}")
            return True
        else:
            print(f"❌ Alert system test failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Alert system test failed: {str(e)}")
        return False

def main():
    print("=" * 60)
    print("🏥 HOME CARE RISK MANAGEMENT SYSTEM - TEST SUITE")
    print("=" * 60)
    print("\nMake sure the server is running on http://localhost:8000\n")
    
    results = []
    
    # Run tests
    results.append(("Health Check", test_health()))
    results.append(("Risk Prediction", test_prediction()))
    results.append(("Alert System", test_alert_system()))
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! System is working correctly.")
    else:
        print("\n⚠️  Some tests failed. Check the errors above.")
        print("\nCommon issues:")
        print("- Is the server running? (python app.py)")
        print("- Are model files present? (best_risk_model.pkl, scaler.pkl)")
        print("- Are dependencies installed? (pip install -r requirements.txt)")

if __name__ == "__main__":
    main()
