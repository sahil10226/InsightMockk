import requests
import os

BASE_URL = "http://127.0.0.1:8000"

def test_gatekeeper():
    print("🛡️ TESTING GATEKEEPER AGENT...\n")

    # --- TEST 1: VOICE PLAN (Bad Plan) ---
    print("[Test 1] Submitting a WEAK Voice Plan...")
    payload_weak = {
        "problem": "Design a URL Shortener",
        "transcript": "I will just use a random number generator for the short link."
    }
    response = requests.post(f"{BASE_URL}/api/submit-plan/voice", json=payload_weak)
    print(f"🤖 AI Says: {response.json()['speak_text']}")
    print(f"🔒 Status: {response.json()['status']}") # Should be REJECTED

    print("-" * 30)

    # --- TEST 2: VOICE PLAN (Good Plan) ---
    print("[Test 2] Submitting a STRONG Voice Plan...")
    payload_strong = {
        "problem": "Design a URL Shortener",
        "transcript": "I will use a base-62 encoding with a distributed key-value store like Redis to map IDs to URLs."
    }
    response = requests.post(f"{BASE_URL}/api/submit-plan/voice", json=payload_strong)
    print(f"🤖 AI Says: {response.json()['speak_text']}")
    print(f"🔓 Status: {response.json()['status']}") # Should be APPROVED

    print("-" * 30)

    # --- TEST 3: VISION PLAN (Image Upload) ---
    print("[Test 3] Uploading 'whiteboard.jpg'...")
    
    if not os.path.exists("whiteboard.jpg"):
        print("❌ Skipping Test 3: 'whiteboard.jpg' not found in folder.")
        return

    with open("whiteboard.jpg", "rb") as img:
        files = {"file": img}
        response = requests.post(f"{BASE_URL}/api/submit-plan/vision", files=files)
    
    data = response.json()
    print(f"🤖 AI Analysis: {data.get('speak_text')}")
    print(f"🖼️ Vision Status: {data.get('status')}")

if __name__ == "__main__":
    test_gatekeeper()