# Backend API Documentation

## Overview

The backend is built with FastAPI and provides RESTful APIs for AI hallucination verification.

## Services

### ClaimExtractor
Extracts sentence-level factual claims from text using NLTK sentence tokenization.

**Methods:**
- `extract_claims(text: str) -> List[str]`: Extracts claims from input text

### EvidenceRetriever
Retrieves evidence from Wikipedia API with caching and rate limiting.

**Methods:**
- `retrieve_evidence(claim: str) -> List[Dict]`: Retrieves evidence for a claim

**Features:**
- Automatic keyword extraction
- Wikipedia API integration
- Caching for performance
- Rate limit management
- Fallback demo data

### Verifier
Hybrid verification using Gemini 1.5 Flash and Sentence-Transformers.

**Methods:**
- `verify_claim(claim: str, evidence: List[Dict]) -> Dict`: Verifies a claim against evidence

**Verification Approach:**
1. Gemini 1.5 Flash: Provides reasoning-based verification
2. Sentence-Transformers: Provides embedding-based similarity
3. Hybrid: Combines both (60% Gemini, 40% embeddings)

### Scorer
Assigns verification status and confidence scores.

**Methods:**
- `score_verification(verification_result: Dict, evidence: List[Dict]) -> Dict`: Scores and labels verification

**Status Thresholds:**
- Verified: confidence ≥ 0.75
- Partially Verified: 0.50 ≤ confidence < 0.75
- Hallucinated: confidence < 0.50

## API Endpoints

See main README.md for detailed API documentation.

## Environment Variables

- `GEMINI_API_KEY`: Required for Gemini LLM verification
- `PORT`: Server port (default: 8000)

## Running

```bash
python main.py
```

Or with uvicorn:
```bash
uvicorn main:app --reload
```

