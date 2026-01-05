from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
import asyncio
from dotenv import load_dotenv
import os

from services.claim_extractor import ClaimExtractor
from services.evidence_retriever import EvidenceRetriever
from services.verifier import Verifier
from services.scorer import Scorer

load_dotenv()

app = FastAPI(
    title="AI Hallucination Verification System",
    description="Verify AI-generated text claims against trusted sources",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
claim_extractor = ClaimExtractor()
evidence_retriever = EvidenceRetriever()
verifier = Verifier()
scorer = Scorer()


class VerificationRequest(BaseModel):
    text: str
    user_prompt: Optional[str] = None


class ClaimVerification(BaseModel):
    claim: str
    status: str  # Verified, Partially Verified, Hallucinated
    confidence: float
    evidence: List[dict]
    explanation: str
    sentence_index: int


class VerificationResponse(BaseModel):
    original_text: str
    claims: List[ClaimVerification]
    overall_confidence: float
    summary: dict
    disclaimer: str = "This system provides claim assessment using Local Llama (Ollama) and Wikipedia-based evidence. It does NOT independently verify facts or access real-time information. Claims lacking named entities or sufficient context are marked as inconclusive. Always consult multiple authoritative sources for definitive fact-checking."


@app.get("/")
async def root():
    return {"message": "AI Hallucination Verification API", "version": "1.0.0"}


@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.get("/list-models")
async def list_models():
    """List available Gemini models"""
    try:
        import google.generativeai as genai
        import os
        
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            return {"status": "error", "message": "No API key found"}
        
        genai.configure(api_key=api_key)
        
        models = []
        for model in genai.list_models():
            if 'generateContent' in model.supported_generation_methods:
                models.append({
                    "name": model.name,
                    "display_name": model.display_name,
                    "description": model.description
                })
        
        return {
            "status": "success",
            "available_models": models
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Error listing models: {str(e)}"
        }

@app.get("/debug-env")
async def debug_env():
    """Debug environment variables"""
    import os
    gemini_key = os.getenv("GEMINI_API_KEY", "NOT_FOUND")
    hf_key = os.getenv("HF_API_KEY") or os.getenv("HF_TOKEN") or "NOT_FOUND"
    news_key = os.getenv("NEWS_API_KEY", "NOT_FOUND")
    
    from services.api_adapter import USE_HUGGINGFACE, USE_LOCAL_EMBEDDINGS
    
    return {
        "gemini_key_first_20": gemini_key[:20] if gemini_key != "NOT_FOUND" else "NOT_FOUND",
        "gemini_key_length": len(gemini_key) if gemini_key != "NOT_FOUND" else 0,
        "hf_key_first_10": hf_key[:10] if hf_key != "NOT_FOUND" else "NOT_FOUND",
        "hf_key_length": len(hf_key) if hf_key != "NOT_FOUND" else 0,
        "news_key_first_10": news_key[:10] if news_key != "NOT_FOUND" else "NOT_FOUND",
        "use_huggingface": USE_HUGGINGFACE,
        "use_local_embeddings": USE_LOCAL_EMBEDDINGS,
        "working_directory": os.getcwd(),
        "env_file_exists": os.path.exists(".env")
    }

@app.get("/test-news")
async def test_news():
    """Test News API key"""
    try:
        import os
        import aiohttp
        import urllib.parse
        
        api_key = os.getenv("NEWS_API_KEY")
        if not api_key:
            return {"status": "error", "message": "No News API key found"}
        
        # Test with a simple query
        search_query = "technology"
        url = f"https://newsapi.org/v2/everything?q={urllib.parse.quote(search_query)}&sortBy=relevancy&pageSize=3&apiKey={api_key}"
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                if response.status == 200:
                    data = await response.json()
                    if data.get("status") == "ok":
                        articles_count = len(data.get("articles", []))
                        return {
                            "status": "success",
                            "message": f"News API is working! Found {articles_count} articles",
                            "articles_found": articles_count,
                            "sample_title": data.get("articles", [{}])[0].get("title", "No title") if data.get("articles") else "No articles"
                        }
                    else:
                        return {
                            "status": "error",
                            "message": f"News API error: {data.get('message', 'Unknown error')}"
                        }
                else:
                    return {
                        "status": "error",
                        "message": f"HTTP {response.status} error from News API"
                    }
    except Exception as e:
        return {
            "status": "error",
            "message": f"News API test failed: {str(e)}"
        }

@app.get("/test-ai")
async def test_ai():
    """Test currently active AI provider"""
    try:
        from services.api_adapter import GenerativeModel, USE_HUGGINGFACE
        
        provider = "Hugging Face" if USE_HUGGINGFACE else "Gemini"
        model = GenerativeModel('gemini-1.5-flash')
        
        response = model.generate_content("Say 'Hello, AI is working!'")
        return {
            "status": "success", 
            "provider": provider,
            "message": f"{provider} is working",
            "response": response.text
        }
    except Exception as e:
        return {
            "status": "error", 
            "message": f"AI error: {str(e)}"
        }

@app.get("/test")
async def test():
    """Simple test endpoint to verify connectivity"""
    return {
        "message": "Backend is working!",
        "timestamp": __import__("datetime").datetime.now().isoformat()
    }


@app.post("/verify", response_model=VerificationResponse)
async def verify_text(request: VerificationRequest):
    try:
        import logging
        logging.basicConfig(level=logging.INFO)
        logger = logging.getLogger(__name__)
        
        logger.info(f"Received verification request for text: {request.text[:100]}...")
        
        # Step 1: Extract claims
        claims = claim_extractor.extract_claims(request.text)
        logger.info(f"Extracted {len(claims)} claims")
        
        if not claims:
            return VerificationResponse(
                original_text=request.text,
                claims=[],
                overall_confidence=1.0,
                summary={"verified": 0, "partially_verified": 0, "hallucinated": 0}
            )
        
        # Step 2: Retrieve evidence and verify each claim in parallel
        async def verify_single_claim(idx, claim):
            try:
                evidence = await evidence_retriever.retrieve_evidence(claim)
                verification_result = await verifier.verify_claim(claim, evidence)
                score_result = scorer.score_verification(verification_result, evidence)
                
                return ClaimVerification(
                    claim=claim,
                    status=score_result["status"],
                    confidence=score_result["confidence"],
                    evidence=score_result["evidence"],
                    explanation=score_result["explanation"],
                    sentence_index=idx
                )
            except Exception as e:
                logger.error(f"Error verifying claim '{claim}': {str(e)}", exc_info=True)
                return ClaimVerification(
                    claim=claim,
                    status="Hallucinated",
                    confidence=0.0,
                    evidence=[],
                    explanation=f"Error: {str(e)}",
                    sentence_index=idx
                )

        # Execute concurrently
        verified_claims = await asyncio.gather(*[verify_single_claim(i, c) for i, c in enumerate(claims)])
        
        # Calculate overall trust score (Verified = 1.0, Partial = 0.5, Hallucinated/Insufficient = 0.0)
        if verified_claims:
            score_map = {"Verified": 1.0, "Partially Verified": 0.5, "Insufficient Evidence": 0.0, "Hallucinated": 0.0}
            overall_trust = sum(score_map.get(c.status, 0.0) for c in verified_claims) / len(verified_claims)
        else:
            overall_trust = 0.0
        
        # Generate summary
        summary = {
            "verified": sum(1 for c in verified_claims if c.status == "Verified"),
            "partially_verified": sum(1 for c in verified_claims if c.status == "Partially Verified"),
            "hallucinated": sum(1 for c in verified_claims if c.status == "Hallucinated" or c.status == "Insufficient Evidence")
        }
        
        return VerificationResponse(
            original_text=request.text,
            claims=verified_claims,
            overall_confidence=overall_trust,
            summary=summary
        )
    
    except Exception as e:
        import logging
        import traceback
        logger = logging.getLogger(__name__)
        logger.error(f"Verification failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Verification failed: {str(e)}")


if __name__ == "__main__":
    port = int(os.getenv("PORT", 8001))
    uvicorn.run(app, host="0.0.0.0", port=port)

