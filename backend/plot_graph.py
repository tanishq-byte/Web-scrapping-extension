import json
import os
import requests

MODEL = "gemini-2.5-flash"
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
CROP_DATA_PATH = os.path.join(OUTPUT_DIR, "crop_data.json")
REPORT_PATH = os.path.join(OUTPUT_DIR, "farmer_report.txt")

if not GEMINI_API_KEY:
    raise RuntimeError("GEMINI_API_KEY is not set. Add it to backend/.env or the environment.")
if not os.path.exists(CROP_DATA_PATH):
    raise FileNotFoundError("crop_data.json not found")

with open(CROP_DATA_PATH, "r", encoding="utf-8") as f:
    crop_data = json.load(f)

prompt = f"""
You are an agricultural market analyst.

Given the following market price data (JSON), generate a farmer-friendly report with:
1. Overall price trend
2. Best zones to sell
3. Lowest price zones
4. Simple advice for farmers
5. No technical jargon

Return plain text only.

DATA:
{json.dumps(crop_data, indent=2)}
"""

payload = {"contents": [{"parts": [{"text": prompt}]}]}
headers = {"Content-Type": "application/json"}
gemini_url = (
    f"https://generativelanguage.googleapis.com/v1beta/models/"
    f"{MODEL}:generateContent"
)

print("Sending data to Gemini...")
response = requests.post(
    gemini_url,
    params={"key": GEMINI_API_KEY},
    headers=headers,
    json=payload,
    timeout=60,
)
response.raise_for_status()

result = response.json()
try:
    report_text = result["candidates"][0]["content"]["parts"][0]["text"]
except (KeyError, IndexError, TypeError) as exc:
    raise RuntimeError("Unexpected Gemini response format") from exc

with open(REPORT_PATH, "w", encoding="utf-8") as f:
    f.write(report_text)

print("Farmer report generated successfully")
