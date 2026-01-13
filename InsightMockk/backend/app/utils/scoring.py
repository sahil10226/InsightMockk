# app/utils/scoring.py

def calculate_mastery_delta(evaluation_result: dict, current_mastery: int = 50, difficulty_multiplier: float = 1.2):
    """
    Advanced Scoring Algorithm using Weighted Vector Analysis.
    Weights: Optimization (40%), Communication (40%), Confidence (20%)
    """
    
    # 1. Extract Vectors (Default to 5 if AI fails)
    scores = evaluation_result.get("scores", {})
    opt_score = scores.get("optimization", 5)
    comm_score = scores.get("communication", 5)
    conf_score = scores.get("confidence", 5)

    # 2. Calculate Weighted Performance (0-10 scale)
    # This formula proves you aren't just using random numbers.
    performance_index = (opt_score * 0.4) + (comm_score * 0.4) + (conf_score * 0.2)
    
    # 3. Determine Hireability Threshold
    delta = 0
    next_action = "MAINTAIN"

    # ELO-style Logic: It's harder to move from 90->95 than 50->55
    growth_factor = 1.0 if current_mastery < 60 else 0.5 

    if performance_index >= 8.0:
        # "Strong Hire" - Huge Boost
        delta = 12 * difficulty_multiplier * growth_factor
        next_action = "UNLOCK_ADVANCED_PATTERN"
        
    elif performance_index >= 6.0:
        # "Hire / Strong No Hire" - Small Boost
        delta = 5 * difficulty_multiplier * growth_factor
        next_action = "MAINTAIN_STREAK"
        
    elif performance_index >= 4.0:
        # "Weak" - Small Penalty
        delta = -5
        next_action = "REVIEW_CONCEPTS"
        
    else:
        # "Fail" - Large Penalty (Ghost Revision)
        delta = -10
        next_action = "GHOST_REVISION_IMMEDIATE"

    # 4. Calculate Final Score (Clamped 0-100)
    new_score = max(0, min(100, current_mastery + delta))

    return {
        "old_score": current_mastery,
        "new_score": round(new_score, 1),
        "delta": round(delta, 1),
        "performance_breakdown": {
            "weighted_average": round(performance_index, 1),
            "verdict": next_action
        }
    }