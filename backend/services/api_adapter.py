"""
Hybrid API setup: Local embeddings + Local/Cloud text generation.
Uses Sentence Transformers locally for embeddings (free, fast, deterministic).
Uses Ollama (local) or cloud API (Gemini/HF) for text generation.
"""
import os
import requests
from dotenv import load_dotenv

load_dotenv()

# Import local embeddings
from services.local_embeddings import embed_content as local_embed_content, get_embedder

# Check for Ollama (Local)
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
USE_OLLAMA = False

try:
    response = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=2)
    if response.status_code == 200:
        USE_OLLAMA = True
        print(f"[INFO] Ollama detected at {OLLAMA_BASE_URL}")
except:
    print("[INFO] Ollama not detected, falling back to cloud APIs")

# Check cloud API keys for fallback
GEMINI_KEY = os.getenv("GEMINI_API_KEY")
HF_KEY = os.getenv("HF_API_KEY") or os.getenv("HF_TOKEN")

USE_HUGGINGFACE = False
USE_LOCAL_EMBEDDINGS = True

# Initialize local embeddings
print("[INFO] Initializing LOCAL embeddings (Sentence Transformers)")
embedder = get_embedder()

# Priority: Ollama -> Gemini -> Hugging Face
if USE_OLLAMA:
    from services.ollama_api import GenerativeModel
    print("[INFO] Using Local Llama (Ollama) for text generation")
elif GEMINI_KEY and len(GEMINI_KEY) > 10:
    import google.generativeai as genai_module
    genai_module.configure(api_key=GEMINI_KEY)
    GenerativeModel = genai_module.GenerativeModel
    print("[INFO] Using Gemini API for text generation")
elif HF_KEY and len(HF_KEY) > 10:
    USE_HUGGINGFACE = True
    from services.huggingface_api import configure as hf_configure, GenerativeModel
    hf_configure(HF_KEY)
    print("[INFO] Using Hugging Face API for text generation")
else:
    print("[WARNING] No AI provider available!")
    class GenerativeModel:
        def __init__(self, *args, **kwargs): pass
        def generate_content(self, *args, **kwargs):
            class DummyResponse:
                def __init__(self): self.text = "Error: No AI provider (Ollama, Gemini, or HF) is available. Please start Ollama or provide an API key."
            return DummyResponse()
        async def generate_content_async(self, *args, **kwargs):
            return self.generate_content()

# Export unified interface
def configure(api_key: str):
    """Configure API (for compatibility)"""
    if not USE_OLLAMA:
        if USE_HUGGINGFACE:
            from services.huggingface_api import configure as hf_configure
            hf_configure(api_key)
        else:
            import google.generativeai as genai
            genai.configure(api_key=api_key)

def embed_content(model: str, content, task_type: str = "semantic_similarity"):
    """Always use local embeddings for performance/cost"""
    return local_embed_content(model, content, task_type)
