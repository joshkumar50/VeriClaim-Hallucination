import asyncio
import time
import sys
import os

sys.path.append(os.getcwd())

async def test_full_pipeline():
    print("=== PERFORMANCE TEST ===\n")
    
    text = "Albert Einstein developed the theory of relativity. He was born in Germany in 1879."
    
    # Test 1: Claim Extraction
    print("1. Testing Claim Extraction...")
    start = time.time()
    from services.claim_extractor import ClaimExtractor
    extractor = ClaimExtractor()
    claims = extractor.extract_claims(text)
    extraction_time = time.time() - start
    print(f"   Claims extracted: {claims}")
    print(f"   Time: {extraction_time:.2f}s\n")
    
    if not claims:
        print("ERROR: No claims extracted!")
        return
    
    # Test 2: Evidence Retrieval
    print("2. Testing Evidence Retrieval...")
    start = time.time()
    from services.evidence_retriever import EvidenceRetriever
    retriever = EvidenceRetriever()
    evidence = await retriever.retrieve_evidence(claims[0])
    retrieval_time = time.time() - start
    print(f"   Evidence retrieved: {len(evidence)} items")
    print(f"   Time: {retrieval_time:.2f}s\n")
    
    # Test 3: Verification
    print("3. Testing Verification...")
    start = time.time()
    from services.verifier import Verifier
    verifier = Verifier()
    result = await verifier.verify_claim(claims[0], evidence)
    verification_time = time.time() - start
    print(f"   Status: {result.get('llm_status', 'N/A')}")
    print(f"   Confidence: {result.get('confidence', 0):.2f}")
    print(f"   Time: {verification_time:.2f}s\n")
    
    # Total
    total_time = extraction_time + retrieval_time + verification_time
    print(f"TOTAL TIME: {total_time:.2f}s")
    
    if total_time > 30:
        print("\n⚠️ WARNING: Total time exceeds 30s - will cause frontend timeout!")
        print("   Recommendation: Reduce LLM calls or increase timeout")

if __name__ == "__main__":
    asyncio.run(test_full_pipeline())
