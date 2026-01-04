from typing import List, Dict


class Scorer:
    """Scores verification results and assigns status labels."""
    
    def __init__(self):
        # STRICT thresholds for conservative verification
        self.verified_threshold = 0.85
        self.partially_verified_threshold = 0.75
        self.insufficient_threshold = 0.60
    
    def score_verification(self, verification_result: Dict, evidence: List[Dict]) -> Dict:
        """
        Score verification and assign status.
        Returns status, confidence, evidence, and explanation.
        """
        confidence = verification_result.get("confidence", 0.0)
        verified = verification_result.get("verified", False)
        partially_verified = verification_result.get("partially_verified", False)
        reasoning = verification_result.get("reasoning", "No reasoning provided.")
        
        # DEBUG: log confidence vs thresholds
        print(f"🔍 DEBUG SCORER: confidence={confidence:.3f} verified_threshold={self.verified_threshold} partially_verified_threshold={self.partially_verified_threshold}")
        
        # Determine status using FINAL thresholds OR LLM status
        if "llm_status" in verification_result:
            status = verification_result["llm_status"]
            # Ensure status matches UI expectations
            valid_statuses = ["Verified", "Partially Verified", "Insufficient Evidence", "Hallucinated"]
            if status not in valid_statuses:
                # Fallback to confidence
                if confidence >= self.verified_threshold: status = "Verified"
                elif confidence >= self.partially_verified_threshold: status = "Partially Verified"
                elif confidence >= self.insufficient_threshold: status = "Insufficient Evidence"
                else: status = "Hallucinated"
        elif confidence >= self.verified_threshold:
            status = "Verified"
        elif confidence >= self.partially_verified_threshold:
            status = "Partially Verified"
        elif confidence >= self.insufficient_threshold:
            status = "Insufficient Evidence"
        else:
            status = "Hallucinated"
        
        # Prepare evidence with relevance scores (filter out invalid evidence)
        scored_evidence = []
        for ev in evidence[:5]:  # Top 5 evidence items
            ev_text = ev.get("text", "")
            # Skip invalid evidence
            if ev_text and ev_text != "No specific evidence found for this claim." and ev.get("relevance_score", 0) > 0:
                scored_evidence.append({
                    "text": ev_text,
                    "source": ev.get("source", "Unknown"),
                    "url": ev.get("url", ""),
                    "relevance_score": ev.get("relevance_score", 0.5)
                })
        
        # If no valid evidence, add a note
        if not scored_evidence:
            scored_evidence.append({
                "text": "No evidence found from trusted sources.",
                "source": "System",
                "url": "",
                "relevance_score": 0.0
            })
        
        # Generate explanation
        explanation = f"{reasoning} Confidence: {confidence:.2%}."
        
        return {
            "status": status,
            "confidence": confidence,
            "evidence": scored_evidence,
            "explanation": explanation
        }

