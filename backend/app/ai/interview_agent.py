import json
import re
from app.ai.gemini_client import call_gemini
from app.ai.gemini_client import call_gemini
from app.ai.prompts import generate_question_prompt, generate_followup_prompt, evaluate_answer_prompt, evaluate_plan_prompt


def clean_json(text: str):
    text = re.sub(r'```json|```', '', text).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # UPDATED FALLBACK TO MATCH NEW STRUCTURE
        return {
            "speak_text": "I understood your answer. Let's proceed.",
            "scores": {"optimization": 5, "communication": 5, "confidence": 5},
            "feedback_tag": "NEUTRAL",
            "status": "REJECTED"
        }
async def evaluate_candidate_plan(problem: str, voice_transcript: str = None, image_bytes: bytes = None):
    print("🔮 Gatekeeper is analyzing plan...")
    
    # Context: Is the user pointing to a whiteboard or speaking?
    context_text = voice_transcript if voice_transcript else "See attached whiteboard diagram."
    
    prompt = evaluate_plan_prompt(problem, context_text)
    
    # Pass image_bytes to the client
    raw_response = await call_gemini(prompt, image_bytes=image_bytes)
    return clean_json(raw_response)
        
async def generate_interview_question(user_code: str, pattern_type: str):
    print(f"Generating question for {pattern_type}...")
    prompt = generate_question_prompt(user_code, pattern_type)
    
    raw_response = await call_gemini(prompt)
    return clean_json(raw_response)

async def evaluate_user_response(original_question: str, voice_transcript: str, turn_count: int = 1):
    print(f"Evaluating Turn {turn_count}: {voice_transcript}")
    
    if turn_count == 1:
        # TURN 1: Don't Grade. Dig Deeper.
        prompt = generate_followup_prompt(original_question, voice_transcript)
        raw_response = await call_gemini(prompt)
        return clean_json(raw_response)
        
    else:
        # TURN 2: Final Grading (The existing logic).
        prompt = evaluate_answer_prompt(original_question, voice_transcript)
        raw_response = await call_gemini(prompt)
        return clean_json(raw_response)