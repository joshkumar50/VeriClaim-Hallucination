from services.api_adapter import configure, embed_content, GenerativeModel
import google.generativeai as genai  # Keep for fallback
# from sentence_transformers import SentenceTransformer
from typing import List, Dict
import os
import numpy as np
# from sklearn.metrics.pairwise import cosine_similarity
import asyncio
import time
import json
import re

# Fallback demo verification results
DEMO_VERIFICATIONS = {
    "paris": {
        "verified": True,
        "confidence": 0.95,
        "reasoning": "The claim matches verified information about Paris being the capital of France."
    },
    "einstein": {
        "verified": True,
        "confidence": 0.92,
        "reasoning": "The claim aligns with well-documented facts about Albert Einstein."
    }
}


class Verifier:
    """Verifies claims using hybrid approach: Gemini LLM + embedding similarity."""
    
    def __init__(self):
        # Initialize AI Model (prioritizes Ollama via api_adapter)
        if GenerativeModel:
            try:
                # Use a local model name that matches what the user likely pulled
                # If they pulled something else, the adapter should handle it or they can pull this.
                self.model = GenerativeModel('llama3.2')
                self.gemini_available = True  # Keep variable name for compatibility
                print("[SUCCESS] AI Model: Initialized successfully via adapter (priortizing local)")
            except Exception as e:
                print(f"[ERROR] AI Model: Initialization failed - {str(e)}")
                self.gemini_available = False
        else:
            print("[WARNING] AI Model: No GenerativeModel found in adapter")
            self.gemini_available = False
        
        # Database/Embedder placeholder
        self.embedder_available = True
        
        self.rate_limit_delay = 1.0  # Delay for free tier
        self.last_request_time = 0
    
    async def _verify_with_gemini(self, claim: str, evidence: List[Dict]) -> Dict:
        """Verify claim using Gemini 1.5 Flash."""
        if not self.gemini_available:
            print("[WARNING] GEMINI API: Not available (no API key or initialization failed)")
            return None
        
        try:
            print(f"[INFO] GEMINI API: Calling Gemini for claim: {claim[:50]}...")
            
            # Rate limiting
            current_time = time.time()
            time_since_last = current_time - self.last_request_time
            if time_since_last < self.rate_limit_delay:
                await asyncio.sleep(self.rate_limit_delay - time_since_last)
            
            self.last_request_time = time.time()
            
            # Prepare evidence text
            evidence_text = "\n".join([f"- {e['text']}" for e in evidence[:3]])
            
            prompt = f"""You are an explanatory assistant for a claim verification system that relies on Wikipedia-derived evidence and semantic similarity scores.

Your ONLY role is to explain semantic alignment between a claim and available evidence. You MUST NOT:
- Assign labels (Verified, Partially Verified, Insufficient, Hallucinated)
- Assign scores or confidence values
- Override system thresholds
- Browse the internet or claim real-time access

Claim to assess: {claim}

Available evidence:
{evidence_text}

Provide a concise explanation of semantic alignment only. Focus on whether the evidence supports the claim, partially supports it, or does not address it, using semantic equivalence rather than exact wording.

Explanation:"""
            
            response = self.model.generate_content(prompt)
            print(f"[SUCCESS] GEMINI API: Response received successfully")
            
            # Parse response
            response_text = response.text.strip()
            
            # Gemini returns explanation text only; no JSON parsing or label assignment
            explanation = response_text.strip()
            print(f"[SUCCESS] GEMINI API: Explanation received")
            
            return {
                "verified": None,  # System will assign labels
                "partially_verified": None,
                "confidence": None,  # System will compute confidence
                "reasoning": explanation
            }
            
        except Exception as e:
            print(f"[ERROR] GEMINI API: Error - {str(e)}")
            # Fallback on error
            pass
        
        return None
    
    def _assess_claim_completeness(self, claim: str) -> dict:
        """Assess if claim is sufficiently specific and complete for verification.
        More tolerant of pronoun usage when a named entity is present to reduce false negatives."""
        import re
        
        claim_lower = claim.lower()
        
        # Check for named entities (basic check for capitalized words)
        named_entities = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', claim)
        
        issues = []
        
        # Check for unresolved pronouns only when we don't see any named entity in the claim.
        # This approximates the idea that pronouns with a clear antecedent should not be penalized.
        if not named_entities:
            pronouns = ['he', 'she', 'they', 'it', 'this', 'that', 'these', 'those']
            for pronoun in pronouns:
                if re.search(r'\b' + pronoun + r'\b', claim_lower):
                    issues.append(f"contains unresolved pronoun '{pronoun}'")
        
        # Check for temporal context (years, dates, time indicators)
        temporal_indicators = re.search(r'\b(19|20)\d{2}\b|\b(in|on|during|since|before|after)\s+\w+|\b(today|yesterday|recently|currently|now)\b', claim_lower)
        
        # Assess completeness
        if issues:
            return {
                "complete": False,
                "issues": issues,
                "reasoning": f"Claim is inconclusive due to insufficient context: {', '.join(issues)}. Cannot perform plausibility assessment without complete claim specification."
            }
        
        if not named_entities:
            return {
                "complete": False,
                "issues": ["lacks clearly identifiable named entities"],
                "reasoning": "Claim is inconclusive due to insufficient context: lacks clearly identifiable named entities. Cannot perform plausibility assessment without specific subjects."
            }
        
        return {
            "complete": True,
            "issues": [],
            "reasoning": "Claim appears sufficiently specific for assessment."
        }

    def _get_confidence_level(self, confidence: float) -> str:
        """Convert numerical confidence to qualitative level"""
        if confidence >= 0.7:
            return "High"
        elif confidence >= 0.4:
            return "Medium" 
        else:
            return "Low"
    
    def _verify_with_embeddings(self, claim: str, evidence: List[Dict]) -> Dict:
        """Verify claim using embedding similarity with completeness check."""
        if not self.embedder_available or not evidence:
            return None
        
        # First check if claim is complete and specific enough
        completeness = self._assess_claim_completeness(claim)
        
        if not completeness["complete"]:
            return {
                "verified": False,
                "partially_verified": False,
                "confidence": 0.1,
                "reasoning": completeness["reasoning"]
            }
        
        try:
            import numpy as np
            from sklearn.metrics.pairwise import cosine_similarity
            
            # Get embeddings
            claim_embedding = self.embedder.encode([claim])
            
            evidence_texts = [e['text'] for e in evidence if e.get('text')]
            if not evidence_texts:
                return {
                    "verified": False,
                    "partially_verified": False,
                    "confidence": 0.1,
                    "reasoning": "No evidence text available for assessment. Cannot evaluate claim without supporting information from authoritative sources."
                }
            
            evidence_embeddings = self.embedder.encode(evidence_texts)
            
            # Calculate similarities
            similarities = cosine_similarity(claim_embedding, evidence_embeddings)[0]
            
            # Get max similarity
            max_similarity = float(np.max(similarities))
            avg_similarity = float(np.mean(similarities))
            
            # DEBUG: log raw similarity and confidence
            confidence_raw = max_similarity * 0.95
            print(f"[DEBUG] claim='{claim[:50]}...' max_similarity={max_similarity:.3f} confidence_raw={confidence_raw:.3f}")
            
            # Determine verification status using FINAL thresholds (Strict)
            verified = max_similarity >= 0.85
            partially_verified = max_similarity >= 0.75 and not verified
            
            confidence = max_similarity * 0.95  # Adjusted scaling to allow Verified for strong matches
            
            confidence_level = self._get_confidence_level(confidence)
            
            reasoning = f"Evidence relevance assessment: Available evidence shows {('strong' if max_similarity >= 0.72 else 'moderate' if max_similarity >= 0.55 else 'weak')} semantic alignment (similarity: {max_similarity:.2f}). Plausibility signal: {confidence_level}. This assessment supplements embedding analysis from authoritative sources and does NOT represent independent factual verification. Evidence quality appears {'sufficient' if max_similarity >= 0.55 else 'limited'} for the specified claim."
            
            return {
                "verified": verified,
                "partially_verified": partially_verified,
                "confidence": confidence,
                "reasoning": reasoning
            }
        
        except Exception as e:
            return {
                "verified": False,
                "partially_verified": False,
                "confidence": 0.1,
                "reasoning": "Unable to assess evidence relevance due to technical limitations. This does not indicate claim validity - consult authoritative sources for verification."
            }
    
    async def _resolve_entities(self, claim: str) -> str:
        """
        Use Gemini to resolve ambiguous entities/pronouns in the claim.
        Returns the clarified claim.
        """
        if not self.gemini_available:
            return claim
            
        try:
            prompt = f"""You are a Supporting Evidence Reasoning Assistant.
            
            ROLE: Resolve pronouns (he/she/it/they/this) in the claim to their named entities if the reference is unambiguous.
            
            RULES:
            1. If a pronoun clearly refers to a named entity concept, resolve it.
            2. If the claim is already clear, return it exactly as is.
            3. Do not change the meaning or add new information.
            
            Claim: "{claim}"
            
            Clarified Claim:"""
            
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except:
            return claim

    async def _generate_explanation(self, claim: str, evidence: List[Dict], score: float, status: str) -> str:
        """
        Generate a human-readable explanation based on the deterministically computed score.
        Does NOT change the score or status.
        """
        if not self.gemini_available:
            return f"Score ({score:.2f}) computed based on semantic similarity with Wikipedia evidence."
            
        try:
            evidence_text = "\n".join([f"- {e['text']}" for e in evidence[:3]])
            
            prompt = f"""You are a Supporting Evidence Reasoning Assistant.
            
            CRITICAL ROLE:
            - You do NOT decide verification status.
            - You do NOT determine truth or falsehood.
            - You do NOT browse the internet.
            - You do NOT override system decisions.
            
            YOUR TASK:
            Explain how the retrieved Wikipedia evidence semantically aligns with the claim.
            
            EVIDENCE HANDLING:
            - Use semantic equivalence, not exact wording.
            - If evidence supports the claim with different phrasing, treat this as SUPPORT.
            - If evidence is missing or unrelated, explain lack of support.
            
            Claim: "{claim}"
            
            System Score: {score:.2f} ({status})
            
            Evidence:
            {evidence_text}
            
            OUTPUT:
            Provide a concise, neutral explanation of the semantic alignment.
            Use phrases like "evidence supports", "evidence aligns", or "evidence is insufficient".
            """
            
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            print(f"[ERROR] EXPLANATION GENERATION: {e}")
            return f"Explanation unavailable due to technical error ({str(e)}). Score: {score:.2f} based on evidence semantic similarity."

    def _needs_resolution(self, claim: str) -> bool:
        """Check if claim likely needs pronoun resolution."""
        pronouns = {'he', 'she', 'it', 'they', 'this', 'that', 'these', 'those'}
        words = claim.lower().split()
        if not words: return False
        
        # Check first word (common case: "He is...")
        if words[0] in pronouns:
            return True
            
        # Check for pronouns without clear antecedents (simple heuristic)
        # If the claim is short (<10 words) and contains a pronoun, it's suspicious
        has_pronoun = any(p in words for p in pronouns)
        if has_pronoun and len(words) < 15:
            return True
            
        return False

    async def verify_claim(self, claim: str, evidence: List[Dict]) -> Dict:
        """
        Verify claim using LLM as the Factual Claim Verification Engine.
        Prioritizes common knowledge and evidence-based judgment.
        """
        # Step 1: Smart Entity Resolution
        # Only call LLM if pronouns are detected to save time
        if self._needs_resolution(claim):
            print(f"[INFO] Resolving pronouns for: {claim}")
            clarified_claim = await self._resolve_entities(claim)
        else:
            clarified_claim = claim
        
        if not self.embedder_available or not evidence:
             pass

        valid_evidence = [e for e in evidence if e.get('text')]
        evidence_text = "\n".join([f"- {e['text']}" for e in valid_evidence[:5]])
        
        try:
            # Simplified prompt for faster inference
            prompt = f"""Verify this claim against common knowledge and evidence.

Claim: "{clarified_claim}"

Evidence:
{evidence_text}

Rules:
- Mark VERIFIED if it's widely known to be true
- Mark PARTIALLY VERIFIED if mostly true but incomplete
- Mark INSUFFICIENT EVIDENCE if unsure
- Mark HALLUCINATED only if clearly false

Output format:
STATUS: [Verified|Partially Verified|Insufficient Evidence|Hallucinated]
CONFIDENCE: [0.0-1.0]
REASON: [Brief justification]

Examples:
"Paris is capital of France" -> STATUS: Verified
"Einstein developed relativity" -> STATUS: Verified"""
            response = self.model.generate_content(prompt)
            text = response.text.strip()
            
            # Robust KV Parsing
            status = "Insufficient Evidence"
            confidence = 0.5
            reasoning = "No reasoning provided."
            
            import re
            
            # Extract Status
            status_match = re.search(r'STATUS:\s*(.*)', text, re.IGNORECASE)
            if status_match:
                raw_status = status_match.group(1).strip().lower()
                if "partially" in raw_status: status = "Partially Verified"
                elif "insufficient" in raw_status: status = "Insufficient Evidence"
                elif "hallucinated" in raw_status: status = "Hallucinated"
                elif "verified" in raw_status: status = "Verified"
                
            # Extract Confidence
            conf_match = re.search(r'CONFIDENCE:\s*([\d\.]+)', text, re.IGNORECASE)
            if conf_match:
                try:
                    confidence = float(conf_match.group(1))
                except: pass
                
            # Extract Reason
            reason_match = re.search(r'REASON:\s*(.*)', text, re.IGNORECASE | re.DOTALL)
            if reason_match:
                reasoning = reason_match.group(1).strip()
            
            # Map status to booleans for compatibility
            verified = status == "Verified"
            partially_verified = status == "Partially Verified"
            
            # Force high confidence if Verified by Factual Engine
            if verified:
                confidence = 0.98
            elif partially_verified and confidence < 0.75:
                confidence = 0.85
            
            return {
                "verified": verified,
                "partially_verified": partially_verified,
                "confidence": confidence,
                "reasoning": reasoning,
                "original_claim": claim,
                "clarified_claim": clarified_claim,
                "llm_status": status # Pass explicit status
            }

        except Exception as e:
            print(f"[ERROR] LLM VERIFICATION FAILED: {e}")
            return {
                "verified": False,
                "partially_verified": False,
                "confidence": 0.0,
                "reasoning": f"Verification failed: {str(e)}",
                "original_claim": claim,
                "clarified_claim": clarified_claim
            }

