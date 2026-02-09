from fastapi import FastAPI, UploadFile, File, HTTPException
import pandas as pd
import shutil
import os
import uuid

from ocr import extract_text
from extractor import extract_medicines
from database import find_alternatives

# ===============================
# 🔥 Gemini AI
# ===============================
import google.generativeai as genai


# =====================================================
# APP INIT
# =====================================================

app = FastAPI(title="Doctor Prescription Analyzer API")


# =====================================================
# PATH SETUP
# =====================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)


# =====================================================
# 🔥 DATABASE (NO CSV DRAMA)
# =====================================================

data = {
    "medicine": [
        "dolo 650",
        "crocin",
        "calpol",
        "augmentin",
        "mox"
    ],
    "chemical": [
        "paracetamol",
        "paracetamol",
        "paracetamol",
        "amoxicillin",
        "amoxicillin"
    ]
}

df = pd.DataFrame(data)

print("✅ Medicine database loaded")


# =====================================================
# 🔥 Gemini Setup
# =====================================================

GEMINI_KEY = os.getenv("GEMINI_KEY")  # set in terminal

if GEMINI_KEY:
    genai.configure(api_key=GEMINI_KEY)
    model = genai.GenerativeModel("gemini-pro")
    print("✅ Gemini connected")
else:
    model = None
    print("⚠️ Gemini key not found (AI disabled)")


# =====================================================
# 🔥 AI explanation function
# =====================================================

def explain_medicines(meds):
    """
    Uses Gemini to explain medicine usage
    """
    explanations = {}

    if not model:
        return {}

    for med in meds:
        try:
            prompt = f"What is {med} medicine used for? Explain briefly."

            response = model.generate_content(prompt)

            explanations[med] = response.text

        except:
            explanations[med] = "No explanation available"

    return explanations


# =====================================================
# HEALTH CHECK
# =====================================================

@app.get("/")
def home():
    return {"status": "API running 🚀"}


# =====================================================
# 🔥 MAIN ENDPOINT
# =====================================================

@app.post("/analyze")
async def analyze_prescription(file: UploadFile = File(...)):
    print("APP HIT")

    try:
        # Save image
        filename = f"{uuid.uuid4()}_{file.filename}"
        path = os.path.join(UPLOAD_DIR, filename)

        with open(path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # OCR
        text = extract_text(path)

        # detect medicines
        meds = extract_medicines(text, df)

        # alternatives
        alts = find_alternatives(meds, df)

        # 🔥 AI explanation
        explanations = explain_medicines(meds)

        return {
            "success": True,
            "extracted_text": text,
            "detected_medicines": meds,
            "alternative_medicines": alts,
            "ai_explanations": explanations
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))