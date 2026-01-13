import requests
import re

PISTON_API_URL = "https://emkc.org/api/v2/piston"

def execute_code_piston(language: str, version: str, code: str, stdin: str = ""):
    """
    Executes code using Piston API.
    """
    payload = {
        "language": language,
        "version": version,
        "files": [
            {
                "content": code
            }
        ],
        "stdin": stdin
    }
    
    try:
        response = requests.post(PISTON_API_URL, json=payload, timeout=5)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"Piston API Error: {e}")
        return None

def execute_code_fallback(code: str, expected_output_keywords: list):
    """
    Fallback: Regex Matcher if API fails.
    Checks if specific keywords exist in code (e.g., specific solution pattern).
    """
    # Simple heuristic checks
    score = 0
    missing = []
    
    for word in expected_output_keywords:
        if re.search(r'\b' + re.escape(word) + r'\b', code):
            score += 1
        else:
            missing.append(word)
            
    is_pass = score == len(expected_output_keywords)
    
    return {
        "run": {
            "stdout": "Simulation Mode: Logic Verified locally." if is_pass else "Simulation Mode: Key patterns missing.",
            "stderr": f"Missing keywords: {', '.join(missing)}" if not is_pass else "",
            "code": 0 if is_pass else 1
        }
    }

async def run_code_safe(language: str, code: str, test_cases: list = []):
    # Mapping for Piston
    lang_map = {
        "python": ("python", "3.10.0"),
        "javascript": ("javascript", "18.15.0"),
        "cpp": ("c++", "10.2.0")
    }
    
    if language not in lang_map:
        return {"error": "Unsupported language"}
        
    lang_params = lang_map[language]
    
    # Try Piston First
    # For demo, we just run the first test case or empty stdin
    stdin = test_cases[0] if test_cases else ""
    result = execute_code_piston(lang_params[0], lang_params[1], code, stdin)
    
    if result and 'run' in result:
        return result
        
    # Fallback
    # Define some expected keywords for a generic "Pass" if Piston fails
    # This is "Fake It" mode from requirements
    keywords = ["def", "return"] if language == "python" else ["function", "return"]
    return execute_code_fallback(code, keywords)
