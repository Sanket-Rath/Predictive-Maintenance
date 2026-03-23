"""
Test script to debug Groq API connection
Run this to check if your API key and model are working correctly
"""
import os
from pathlib import Path
import requests
import json

def _read_key_from_env_example() -> str:
    env_example_path = Path(__file__).resolve().parent / ".env.example"
    if not env_example_path.exists():
        return ""

    for raw_line in env_example_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        if key.strip() == "GROQ_API_KEY":
            return value.strip().strip('"').strip("'")
    return ""


GROQ_API_KEY = os.getenv("GROQ_API_KEY") or _read_key_from_env_example()
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"

# Test with a simple prompt
test_prompt = "Say hello in one sentence."

headers = {
    "Authorization": f"Bearer {GROQ_API_KEY}",
    "Content-Type": "application/json"
}

# Try different models
models_to_test = [
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant",
    "gemma2-9b-it"
]

print("Testing Groq API connection...\n")
print("=" * 50)

if not GROQ_API_KEY:
    raise RuntimeError("GROQ_API_KEY is not set. Please export it before running this script.")

for model in models_to_test:
    print(f"\nTrying model: {model}")
    body = {
        "model": model,
        "messages": [{"role": "user", "content": test_prompt}],
        "temperature": 0.2,
        "max_tokens": 50
    }
    
    try:
        res = requests.post(GROQ_API_URL, json=body, headers=headers, timeout=30)
        print(f"Status Code: {res.status_code}")
        
        if res.status_code == 200:
            response_data = res.json()
            print(f"✅ SUCCESS with model: {model}")
            print(f"Response: {response_data.get('choices', [{}])[0].get('message', {}).get('content', 'No content')}")
            break
        else:
            print(f"❌ Failed with status {res.status_code}")
            try:
                error_data = res.json()
                print(f"Error details: {json.dumps(error_data, indent=2)}")
            except:
                print(f"Error text: {res.text}")
                
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {str(e)}")

print("\n" + "=" * 50)
print("\nIf all models failed, check:")
print("1. Your API key is valid and not expired")
print("2. You have API credits/quota available")
print("3. Your internet connection is working")
print("4. The Groq API service is operational")

