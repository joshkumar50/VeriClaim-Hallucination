"""
Ollama API Adapter for local Llama integration.
Provides standard interfaces for text generation and embeddings.
"""
import requests
import json
from typing import List, Dict, Union, Optional

class OllamaAPI:
    """Adapter for Ollama local API"""
    
    def __init__(self, base_url: str = "http://localhost:11434", model: str = "llama3.2"):
        self.base_url = base_url
        self.model = model
        
    def generate_content(self, prompt: str, system: Optional[str] = None) -> Dict:
        """Generate text using local Llama model"""
        url = f"{self.base_url}/api/generate"
        
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.3,
                "top_p": 0.9,
            }
        }
        
        if system:
            payload["system"] = system
            
        try:
            response = requests.post(url, json=payload, timeout=60)
            if response.status_code == 200:
                result = response.json()
                return {"text": result.get("response", "").strip()}
            else:
                raise Exception(f"Ollama API Error: {response.status_code} - {response.text}")
        except Exception as e:
            raise Exception(f"Failed to connect to Ollama: {str(e)}. Is Ollama running?")

    def embed_content(self, content: Union[str, List[str]]) -> Dict:
        """Generate embeddings using local Llama model"""
        url = f"{self.base_url}/api/embeddings"
        
        texts = [content] if isinstance(content, str) else content
        embeddings = []
        
        for text in texts:
            payload = {
                "model": self.model,
                "prompt": text
            }
            response = requests.post(url, json=payload)
            if response.status_code == 200:
                embeddings.append(response.json().get("embedding"))
            else:
                raise Exception(f"Ollama Embedding Error: {response.status_code}")
                
        return {"embedding": embeddings}

class GenerativeModel:
    """Wrapper class matching Gemini's GenerativeModel interface"""
    
    def __init__(self, model_name: str):
        # We ignore the model_name passed in for now and use the one configured in OllamaAPI
        # Or we can map it if needed.
        self.api = OllamaAPI(model=model_name)
        
    def generate_content(self, prompt: str) -> "GenerateContentResponse":
        result = self.api.generate_content(prompt)
        return GenerateContentResponse(result["text"])
    
    async def generate_content_async(self, prompt: str) -> "GenerateContentResponse":
        return self.generate_content(prompt)

class GenerateContentResponse:
    """Response wrapper matching Gemini API"""
    def __init__(self, text: str):
        self.text = text
