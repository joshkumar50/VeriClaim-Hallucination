import asyncio
import time

async def quick_test():
    text = "Paris is the capital of France."
    
    print("Testing single claim:")
    start = time.time()
    
    from services.claim_extractor import ClaimExtractor
    extractor = ClaimExtractor()
    claims = extractor.extract_claims(text)
    t1 = time.time() - start
    
    from services.evidence_retriever import EvidenceRetriever
    retriever = EvidenceRetriever()
    evidence = await retriever.retrieve_evidence(claims[0] if claims else text)
    t2 = time.time() - start - t1
    
    from services.verifier import Verifier
    verifier = Verifier()
    result = await verifier.verify_claim(claims[0] if claims else text, evidence)
    t3 = time.time() - start - t1 - t2
    
    total = time.time() - start
    
    print(f"Extraction: {t1:.1f}s")
    print(f"Retrieval: {t2:.1f}s")
    print(f"Verification: {t3:.1f}s")
    print(f"TOTAL: {total:.1f}s")
    print(f"Status: {result.get('llm_status')}")

asyncio.run(quick_test())
