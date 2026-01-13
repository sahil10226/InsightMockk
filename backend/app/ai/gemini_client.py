import os
import requests
import json
import base64
from dotenv import load_dotenv

load_dotenv()

# DIRECT API CONNECTION (Bypassing the SDK issues)
API_KEY = os.getenv("GOOGLE_API_KEY")

BASE_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"

async def call_gemini(prompt: str, image_bytes: bytes = None, system_instruction: str = "") -> str:
    if not API_KEY:
        return '{"speak_text": "Error: API Key missing.", "status": "REJECTED"}'

    url = f"{BASE_URL}?key={API_KEY}"
    headers = {'Content-Type': 'application/json'}
    
    # 1. Construct the Text Part
    full_text = f"{system_instruction}\n\nUser Input: {prompt}"
    parts = [{"text": full_text}]
    
    # 2. Add Image Part if provided (✅ FIXED: Handles bytes directly)
    if image_bytes:
        try:
            # Convert raw bytes to Base64 string directly
            encoded_string = base64.b64encode(image_bytes).decode('utf-8')
            parts.append({
                "inline_data": {
                    "mime_type": "image/jpeg", 
                    "data": encoded_string
                }
            })
        except Exception as e:
            print(f"Image Encoding Error: {e}")
            return '{"speak_text": "Error processing image.", "status": "REJECTED"}'

    payload = {
        "contents": [{"parts": parts}]
    }

    try:
        response = requests.post(url, headers=headers, json=payload)
        
        if response.status_code == 200:
            data = response.json()
            try:
                return data['candidates'][0]['content']['parts'][0]['text']
            except (KeyError, IndexError):
                return '{"speak_text": "Empty response from AI.", "status": "REJECTED"}'
        else:
            print(f"Gemini API Error: {response.status_code} - {response.text}")
            return '{"speak_text": "Server error.", "status": "REJECTED"}'
            
    except Exception as e:
        print(f"Network Connection Error: {e}")
        return '{"speak_text": "Connection failed.", "status": "REJECTED"}'
    if not API_KEY:
        return '{"speak_text": "Error: API Key missing in .env file.", "score": 0}'

    url = f"{BASE_URL}?key={API_KEY}"
    headers = {'Content-Type': 'application/json'}
    
    # Combine system instruction into the prompt for better adherence
    full_text = f"{system_instruction}\n\nUser Input: {prompt}"
    
    payload = {
        "contents": [{
            "parts": [{"text": full_text}]
        }]
    }

    try:
        response = requests.post(url, headers=headers, json=payload)
        
        if response.status_code == 200:
            data = response.json()
            try:
                # Extract text from Gemini's complex JSON response
                return data['candidates'][0]['content']['parts'][0]['text']
            except (KeyError, IndexError):
                return '{"speak_text": "I received an empty response from the AI.", "score": 5}'
        else:
            print(f"Gemini API Error: {response.status_code} - {response.text}")
            return '{"speak_text": "I am having trouble connecting to the server.", "score": 5}'
            
    except Exception as e:
        print(f"Network Connection Error: {e}")
        return '{"speak_text": "Connection failed. Please check your internet.", "score": 0}'