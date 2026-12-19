import json
import os
import requests

MODEL = "gemini-2.5-flash"
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
INPUT_JSON = os.path.join(OUTPUT_DIR, "crop_data.json")
REPORT_FILE = os.path.join(OUTPUT_DIR, "farmer_report.txt")

if not GEMINI_API_KEY:
    raise RuntimeError("GEMINI_API_KEY is not set. Add it to backend/.env or the environment.")

if not os.path.exists(INPUT_JSON):
    raise RuntimeError("crop_data.json not found")

with open(INPUT_JSON, "r", encoding="utf-8") as f:
    data = json.load(f)

prompt = f"""
You are an agricultural market expert.

Generate a farmer-friendly market report with:
- Average price
- Best selling centre and zone
- Lowest price centre and zone
- Clear selling advice

DATA:
{json.dumps(data["data"], indent=2)}
"""

payload = {"contents": [{"parts": [{"text": prompt}]}]}
headers = {"Content-Type": "application/json"}
gemini_url = (
    f"https://generativelanguage.googleapis.com/v1beta/models/"
    f"{MODEL}:generateContent"
)

response = requests.post(
    gemini_url,
    params={"key": GEMINI_API_KEY},
    headers=headers,
    json=payload,
    timeout=60,
)
response.raise_for_status()

result = response.json()
report_text = result["candidates"][0]["content"]["parts"][0]["text"]

os.makedirs(OUTPUT_DIR, exist_ok=True)
with open(REPORT_FILE, "w", encoding="utf-8") as f:
    f.write(report_text)

print("Farmer report generated successfully")
