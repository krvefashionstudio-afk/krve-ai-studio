import random
import requests
from fastapi import HTTPException, FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Frontend ko connect karne ke liye CORS policy open
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# OTP temporary store karne ke liye list
otp_store = {}

# 🔒 Apni Fast2SMS se copy ki hui nayi key yahan quotation marks ke andar dalo
FAST2SMS_API_KEY = "YOUR_NEW_FAST2SMS_KEY_HERE"

@app.get("/")
def home():
    return {"project": "KRVE AI Studio Backend", "status": "Running"}

@app.post("/api/v1/send-otp")
async def send_otp(phone: str):
    if len(phone) != 10 or not phone.isdigit():
        raise HTTPException(status_code=400, detail="Bhai, sahi 10-digit number dalo.")

    # 1. 6-Digit Code Generate kiya
    generated_otp = str(random.randint(100000, 999999))
    otp_store[phone] = generated_otp

    # 2. Fast2SMS Developer URL and Message configuration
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
        # 3. Fast2SMS server ko API hit mari
        response = requests.post(url, json=payload, headers=headers)
        response_data = response.json()
        
        if response_data.get("return") is True:
            return {"status": "success", "message": "OTP sent straight to your phone!"}
        else:
            raise HTTPException(status_code=500, detail="Gateway balance error or config issue.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/verify-otp")
async def verify_otp(phone: str, otp: str):
    if phone in otp_store and otp_store[phone] == otp:
        del otp_store[phone]
        return {"status": "verified"}
    raise HTTPException(status_code=400, detail="Galat OTP enter kiya hai bhai.")