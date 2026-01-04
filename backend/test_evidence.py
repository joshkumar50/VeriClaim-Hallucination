"""Quick test script to verify evidence retrieval works"""
import asyncio
from services.evidence_retriever import EvidenceRetriever

async def test():
    retriever = EvidenceRetriever()
    
    # Test with the problematic claim
    claim = "new delhi is capital of india"
    print(f"Testing claim: {claim}")
    print("Retrieving evidence...")
    
    evidence = await retriever.retrieve_evidence(claim)
    
    print(f"\nFound {len(evidence)} evidence items:")
    for i, ev in enumerate(evidence, 1):
        print(f"\n{i}. {ev.get('text', 'N/A')[:100]}...")
        print(f"   Source: {ev.get('source')}")
        print(f"   URL: {ev.get('url')}")
        print(f"   Relevance: {ev.get('relevance_score', 0)}")

if __name__ == "__main__":
    asyncio.run(test())

