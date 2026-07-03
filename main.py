import random
import requests
import os
from fastapi import HTTPException, FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Frontend integration ke liye CORS enable kiya
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Temporary in-memory database OTP save karne ke liye
otp_store = {}

# SECURE CONFIGURATION: Yeh Render dashboard ke Environment panel se key uthayega
FAST2SMS_API_KEY = os.environ.get("FAST2SMS_API_KEY", "")

@app.get("/")
def home():
    return {"project": "KRVE AI Studio Backend", "status": "Running"}

@app.post("/api/v1/send-otp")
async def send_otp(phone: str):
    if len(phone) != 10 or not phone.isdigit():
        raise HTTPException(status_code=400, detail="Bhai, valid 10-digit number enter kijiye.")

    if not FAST2SMS_API_KEY:
        raise HTTPException(status_code=500, detail="Backend configuration error: API Key missing on Render settings.")

    # 1. Secure 6-Digit Code Generation
    generated_otp = str(random.randint(100000, 999999))
    otp_store[phone] = generated_otp

    # 2. Fast2SMS Developer Route Config (Bypassing Indian DLT Laws for testing)
    url = "https://www.fast2sms.com/dev/bulkV2"
    payload = {
        "route": "v3",
        "sender_id": "TXTIND",
        "message": f"Your KrvE AI Studio Verification Code is: {generated_otp}",
        "language": "english",
        "numbers": phone,
    }
    headers = {
        "authorization": FAST2SMS_API_KEY,
        "Content-Type": "application/json"
    }

    try:
        # 3. Request hitting Fast2SMS Cloud Server
        response = requests.post(url, json=payload, headers=headers)
        response_data = response.json()
        
        if response_data.get("return") is True:
            print(f"[KrvE Cloud] OTP successfully transmitted to network for +91{phone}")
            return {"status": "success", "message": "OTP delivered straight to the handset"}
        else:
            print(f"[KrvE Error Log] Fast2SMS rejected request: {response_data}")
            raise HTTPException(status_code=500, detail=f"Fast2SMS API Error: {response_data.get('message')}")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to bridge connection to telecom operator: {str(e)}")

@app.post("/api/v1/verify-otp")
async def verify_otp(phone: str, otp: str):
    if phone in otp_store and otp_store[phone] == otp:
        del otp_store[phone] # Token clear secure way mein verify hone ke baad
        return {"status": "verified"}
    raise HTTPException(status_code=400, detail="Bhai, galat OTP enter kiya hai.")
