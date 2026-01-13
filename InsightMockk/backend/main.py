from fastapi import FastAPI, HTTPException, UploadFile, File, Request, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from contextlib import asynccontextmanager
from firebase_admin import auth
from app.ai.interview_agent import generate_interview_question, evaluate_user_response, evaluate_candidate_plan
from app.utils.scoring import calculate_mastery_delta
from app.utils.firestore_db import init_firestore, db, get_or_create_user
from app.utils.piston_client import run_code_safe

# --- AUTH DEPENDENCY ---
async def get_current_user(authorization: str = Header(None)):
    """
    Verifies Firebase Token. 
    If running primarily in "Offline Demo Mode" without real Firebase credentials, 
    we accepts a raw email provided in the header for simplicity, 
    BUT for a real implementation, we define the standard token check.
    """
    if not authorization:
        # Allow unauthenticated access for simple health checks or public endpoints if needed
        # But for dashboard, we might raise or return Anonymous
        raise HTTPException(status_code=401, detail="Missing Authorization Header")
    
    token = authorization.replace("Bearer ", "")
    
    # 1. DEV HACK: If token is just an email (for testing without frontend auth setup), proceed
    if "@" in token and len(token) < 50: 
        # Mock Object for Dev
        return {
            "uid": f"mock_{token}", 
            "email": token, 
            "displayName": "Test User"
        }

    # 2. PROD: Verify Real Firebase Token
    try:
        # Only works if firebase-admin is initialized with creds
        decoded_token = auth.verify_id_token(token)
        return decoded_token
    except Exception as e:
        print(f"Auth Error: {e}")
        # Assuming Mock Mode if we can't verify (e.g., no Creds file)
        # In a real rigorous security app, we'd strict fail. 
        # For this hackathon demo where creds might be missing:
        raise HTTPException(status_code=401, detail="Invalid Authentication Token")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize Firestore (or Mock) on startup
    init_firestore()
    yield

app = FastAPI(lifespan=lifespan)

# Allow CORS for Frontend (Vite usually on 5173)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For demo purposes, allow all. In prod, lock this down.
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Data Models
class CodeSubmission(BaseModel):
    code: str
    problem_title: str # Changed from pattern to match requirements

class ExecuteRequest(BaseModel):
    language: str
    code: str
    test_cases: list[str] = []

class VoiceResponse(BaseModel):
    question: str
    transcript: str
    turn_count: int = 1 

class VoicePlan(BaseModel):
    problem: str
    transcript: str

class CheatLog(BaseModel):
    user_id: str
    problem_id: str
    action: str = "paste_detected"

@app.get("/")
def home():
    return {"status": "DSA InsightMock Agent Online", "mode": "Gatekeeper Active"}

# --- PHASE 2: CODE EXECUTION & DASHBOARD ---

@app.post("/api/execute-code")
async def api_execute_code(request: ExecuteRequest):
    """
    Executes code via Piston API with fallback to Regex Matcher.
    """
    return await run_code_safe(request.language, request.code, request.test_cases)

@app.post("/api/auth/login")
async def api_auth_login(user_token: dict = Depends(get_current_user)):
    """
    Called by Frontend after Google Login.
    Ensures user is in Firestore.
    """
    user_data = get_or_create_user(user_token)
    return {"status": "success", "user": user_data}

@app.get("/api/dashboard")
def api_dashboard(user=Depends(get_current_user)):
    """
    Hardcoded logic for the demo: If User = 'Demo User', always show specific problems.
    """
    user_email = user.get("email", "")
    print(f"Loading Dashboard for: {user_email}")

    if "demo" in user_email.lower():
        # Hardcoded specific stack for the demo
        return {
            "daily_challenges": [
                {
                    "id": "sw-1",
                    "title": "Longest Substring Without Repeating Characters",
                    "status": "FAILED_LAST_ATTEMPT", 
                    "reason": "You struggled with HashMap optimization 3 days ago.",
                    "type": "Challenge"
                },
                {
                    "id": "tp-1",
                    "title": "Container With Most Water",
                    "status": "PENDING_REVIEW",
                    "type": "Revision"
                }
            ],
            "user_stats": {
                "mastery_score": 65,
                "streak": 12,
                "weaknesses": ["Sliding Window", "Dynamic Programming"]
            }
        }
    
    # Generic return for other users
    return {
        "daily_challenges": [],
        "user_stats": {"mastery_score": 0}
    }

@app.post("/api/log-cheat")
def api_log_cheat(log: CheatLog):
    """
    Logs copy-paste attempts to Firestore (or Mock).
    """
    if db:
        # If DB is available, log it
        try:
            db.collection("integrity_logs").add(log.dict())
            return {"status": "logged", "warning": "Academic integrity check failed."}
        except:
            pass
            
    print(f"CHEAT DETECTED: {log}")
    return {"status": "logged", "warning": "Academic integrity check failed."}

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

# --- PHASE 3: INTERVIEWER (Code Check) ---

@app.post("/api/generate-question")
async def api_generate_question(submission: CodeSubmission):
    # Uses the new Phase 3 system prompt logic
    return await generate_interview_question(submission.code, submission.problem_title)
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