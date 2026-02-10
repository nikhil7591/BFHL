from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from typing import List
import math
import os
import requests
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

# CORS — allow public access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

OFFICIAL_EMAIL = os.getenv("OFFICIAL_EMAIL", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# ---------------- UTIL FUNCTIONS ---------------- #

def fibonacci(n: int):
    if not isinstance(n, int) or isinstance(n, bool):
        raise TypeError("Input must be an integer")
    if n < 0:
        raise ValueError("Input must be non-negative")
    seq = []
    a, b = 0, 1
    for _ in range(n):
        seq.append(a)
        a, b = b, a + b
    return seq

def is_prime(num: int):
    if not isinstance(num, int) or isinstance(num, bool):
        return False
    if num < 2:
        return False
    for i in range(2, int(math.sqrt(num)) + 1):
        if num % i == 0:
            return False
    return True

def lcm_array(arr: List[int]):
    if not isinstance(arr, list) or len(arr) == 0:
        raise ValueError("Input must be a non-empty array of integers")
    for item in arr:
        if not isinstance(item, int) or isinstance(item, bool):
            raise TypeError("All elements must be integers")
        if item == 0:
            raise ValueError("Elements must be non-zero")
    lcm_val = arr[0]
    for i in arr[1:]:
        lcm_val = abs(lcm_val * i) // math.gcd(lcm_val, i)
    return lcm_val

def hcf_array(arr: List[int]):
    if not isinstance(arr, list) or len(arr) == 0:
        raise ValueError("Input must be a non-empty array of integers")
    for item in arr:
        if not isinstance(item, int) or isinstance(item, bool):
            raise TypeError("All elements must be integers")
    hcf_val = arr[0]
    for i in arr[1:]:
        hcf_val = math.gcd(hcf_val, i)
    return hcf_val

def ai_answer(question: str):
    if not isinstance(question, str) or not question.strip():
        raise ValueError("Question must be a non-empty string")
    if not GEMINI_API_KEY:
        raise Exception("AI API key not configured")

    # Try multiple models in case one is rate-limited
    models = ["gemini-2.0-flash", "gemini-1.5-flash"]
    
    for model in models:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        headers = {"Content-Type": "application/json"}
        payload = {
            "contents": [{
                "parts": [{"text": f"Answer the following question in exactly one word only. No punctuation, no explanation. Question: {question}"}]
            }]
        }
        params = {"key": GEMINI_API_KEY}

        try:
            res = requests.post(url, headers=headers, json=payload, params=params, timeout=15)
        except requests.exceptions.Timeout:
            continue
        except requests.exceptions.RequestException:
            continue

        if res.status_code == 200:
            data = res.json()
            text = data["candidates"][0]["content"]["parts"][0]["text"]
            cleaned = text.strip().strip(".,!?;:\"'").split()[0] if text.strip() else ""
            return cleaned
    
    raise Exception("AI API error - all models failed")

# ---------------- API ENDPOINTS ---------------- #

@app.get("/health")
def health():
    return {
        "is_success": True,
        "official_email": OFFICIAL_EMAIL
    }

@app.get("/bfhl")
def bfhl_get():
    return {
        "is_success": True,
        "official_email": OFFICIAL_EMAIL
    }

@app.post("/bfhl")
async def bfhl(request: Request):
    # Parse JSON body
    try:
        body = await request.json()
    except Exception:
        return JSONResponse(
            status_code=400,
            content={
                "is_success": False,
                "official_email": OFFICIAL_EMAIL,
                "data": None
            }
        )

    # Validate: body must be a dict with exactly one key
    if not isinstance(body, dict) or len(body) != 1:
        return JSONResponse(
            status_code=400,
            content={
                "is_success": False,
                "official_email": OFFICIAL_EMAIL,
                "data": None
            }
        )

    key, value = next(iter(body.items()))
    valid_keys = {"fibonacci", "prime", "lcm", "hcf", "AI"}

    if key not in valid_keys:
        return JSONResponse(
            status_code=400,
            content={
                "is_success": False,
                "official_email": OFFICIAL_EMAIL,
                "data": None
            }
        )

    try:
        if key == "fibonacci":
            if not isinstance(value, int) or isinstance(value, bool):
                return JSONResponse(
                    status_code=400,
                    content={"is_success": False, "official_email": OFFICIAL_EMAIL, "data": None}
                )
            data = fibonacci(value)

        elif key == "prime":
            if not isinstance(value, list):
                return JSONResponse(
                    status_code=400,
                    content={"is_success": False, "official_email": OFFICIAL_EMAIL, "data": None}
                )
            data = [x for x in value if is_prime(x)]

        elif key == "lcm":
            if not isinstance(value, list):
                return JSONResponse(
                    status_code=400,
                    content={"is_success": False, "official_email": OFFICIAL_EMAIL, "data": None}
                )
            data = lcm_array(value)

        elif key == "hcf":
            if not isinstance(value, list):
                return JSONResponse(
                    status_code=400,
                    content={"is_success": False, "official_email": OFFICIAL_EMAIL, "data": None}
                )
            data = hcf_array(value)

        elif key == "AI":
            if not isinstance(value, str):
                return JSONResponse(
                    status_code=400,
                    content={"is_success": False, "official_email": OFFICIAL_EMAIL, "data": None}
                )
            data = ai_answer(value)

        return {
            "is_success": True,
            "official_email": OFFICIAL_EMAIL,
            "data": data
        }

    except (ValueError, TypeError):
        return JSONResponse(
            status_code=400,
            content={
                "is_success": False,
                "official_email": OFFICIAL_EMAIL,
                "data": None
            }
        )
    except Exception:
        return JSONResponse(
            status_code=500,
            content={
                "is_success": False,
                "official_email": OFFICIAL_EMAIL,
                "data": None
            }
        )
