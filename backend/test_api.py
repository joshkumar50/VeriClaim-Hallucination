"""
Simple test script for the verification API.
Run this after starting the backend server to test the API.
"""

import requests
import json

API_URL = "http://127.0.0.1:8001"

def test_health():
    """Test health endpoint"""
    print("Testing health endpoint...")
    response = requests.get(f"{API_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()

def test_verify():
    """Test verification endpoint"""
    print("Testing verification endpoint...")
    
    test_text = "Paris is the capital of France. The city is located on the Seine River. Albert Einstein developed the theory of relativity."
    
    payload = {
        "text": test_text
    }
    
    print(f"Input text: {test_text}")
    print("Sending request...")
    
    response = requests.post(f"{API_URL}/verify", json=payload)
    
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"\nResults:")
        print(f"Overall Confidence: {result['overall_confidence']:.2%}")
        print(f"Summary: {result['summary']}")
        print(f"\nClaims found: {len(result['claims'])}")
        
        for i, claim in enumerate(result['claims'], 1):
            print(f"\nClaim {i}:")
            print(f"  Text: {claim['claim']}")
            print(f"  Status: {claim['status']}")
            print(f"  Confidence: {claim['confidence']:.2%}")
            print(f"  Evidence sources: {len(claim['evidence'])}")
    else:
        print(f"Error: {response.text}")
    
    print()

if __name__ == "__main__":
    print("=" * 50)
    print("AI Hallucination Verification API Test")
    print("=" * 50)
    print()
    
    try:
        test_health()
        test_verify()
        print("[SUCCESS] All tests completed!")
    except requests.exceptions.ConnectionError:
        print("[ERROR] Error: Could not connect to API.")
        print("   Make sure the backend server is running on http://localhost:8001")
    except Exception as e:
        print(f"[ERROR] Error: {e}")

