from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel
from app.ai.interview_agent import generate_interview_question, evaluate_user_response, evaluate_candidate_plan
from app.utils.scoring import calculate_mastery_delta

app = FastAPI()

# Data Models
class CodeSubmission(BaseModel):
    code: str
    pattern: str


class VoiceResponse(BaseModel):
    question: str
    transcript: str
    turn_count: int = 1 

class VoicePlan(BaseModel):
    problem: str
    transcript: str

@app.get("/")
def home():
    return {"status": "DSA InsightMock Agent Online", "mode": "Gatekeeper Active"}

# --- PHASE 1: GATEKEEPER (Plan Check) ---

@app.post("/api/submit-plan/voice")
async def api_submit_voice_plan(plan: VoicePlan):
    # User speaks their plan logic
    return await evaluate_candidate_plan(problem=plan.problem, voice_transcript=plan.transcript)

@app.post("/api/submit-plan/vision")
async def api_submit_vision_plan(file: UploadFile = File(...)):
    # User uploads a whiteboard image
    image_data = await file.read()
    
    # We default the problem statement for the demo, or send it as Form data
    return await evaluate_candidate_plan(
        problem="Design a URL Shortener using Scalable Architecture", 
        image_bytes=image_data
    )

# --- PHASE 2: INTERVIEWER (Code Check) ---

@app.post("/api/generate-question")
async def api_generate_question(submission: CodeSubmission):
    return await generate_interview_question(submission.code, submission.pattern)
 # Default to Turn 1

@app.post("/api/evaluate-voice")
async def api_evaluate_voice(voice: VoiceResponse):
    # Pass the turn count to the agent
    result = await evaluate_user_response(
        voice.question, 
        voice.transcript, 
        voice.turn_count
    )
    
    # Logic: If Turn 1, we don't score yet. We just continue.
    if voice.turn_count == 1:
        return {
            "feedback": result, # Contains the Next Question
            "status": "CONTINUE"
        }
    
    # Logic: If Turn 2, we calculate the score.
    else:
        progress = calculate_mastery_delta(result, current_mastery=50)
        return {
            "feedback": result,
            "progress": progress,
            "status": "FINISHED"
        }

if __name__ == "__main__":
    import uvicorn
    # Verify we are running on port 8000
    uvicorn.run(app, host="127.0.0.1", port=8000)