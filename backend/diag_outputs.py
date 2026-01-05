import asyncio
import json
from services.claim_extractor import ClaimExtractor
from services.evidence_retriever import EvidenceRetriever
from services.verifier import Verifier
from services.scorer import Scorer

async def diagnostic():
    extractor = ClaimExtractor()
    retriever = EvidenceRetriever()
    verifier = Verifier()
    scorer = Scorer()
    
    # The problematic text from the user's screenshot
    text = "Elon Musk founded Apple in 1976. He also invented the lightbulb."
    
    print("\n--- STEP 1: EXTRACTION ---")
    claims = extractor.extract_claims(text)
    print(f"Extracted: {claims}")
    
    for claim in claims:
        print(f"\n--- TRACING CLAIM: {claim} ---")
        
        # Trace Query Generation
        queries = await retriever._generate_search_queries(claim)
        print(f"Generated Queries: {queries}")
        
        # Trace Retrieval
        evidence = await retriever.retrieve_evidence(claim)
        print(f"Retrieved {len(evidence)} evidence snippets")
        for e in evidence[:2]:
            print(f"  Snippet: {e['text'][:100]}... (Rel: {e.get('relevance_score', 0):.2f})")
            
        # Trace Verification
        result = await verifier.verify_claim(claim, evidence)
        print(f"Raw Verifier Output: {result}")
        
        # Trace Scoring
        final = scorer.score_verification(result, evidence)
        print(f"Final Scored Output: {final['status']} (Conf: {final['confidence']:.2%})")

if __name__ == "__main__":
    asyncio.run(diagnostic())
