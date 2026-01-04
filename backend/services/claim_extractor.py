import re
import nltk
from typing import List

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt', quiet=True)

try:
    nltk.data.find('tokenizers/punkt_tab')
except LookupError:
    nltk.download('punkt_tab', quiet=True)


class ClaimExtractor:
    """Extracts factual claims from text at sentence level."""
    
    def __init__(self):
        self.sentence_tokenizer = nltk.tokenize.sent_tokenize
    
    def extract_claims(self, text: str) -> List[str]:
        """
        Extract atomic factual claims from text using Gemini.
        Decomposes complex sentences into independent, verifiable facts.
        """
        if not text or not text.strip():
            return []
            
        from services.api_adapter import GenerativeModel
        
        try:
            model = GenerativeModel('llama3.2')
            
            prompt = f"""You are a strict text analyzer. Your goal is to DECOMPOSE the input text into atomic claims.
            
RULES:
1. Extract claims EXACTLY as stated, BUT verify they are standalone.
2. REPLACE nouns/pronouns so every claim makes sense in isolation.
   - BAD: "It was released in 1991." (Who is it?)
   - GOOD: "The Python programming language was released in 1991."
   - BAD: "He was born in Germany."
   - GOOD: "Albert Einstein was born in Germany."
3. Do NOT correct false facts (e.g. if text says "Elon founded Apple", extract "Elon Musk founded Apple").
4. Output specific atomic claims.

Input Text:
\"\"\"
{text}
\"\"\"

Output format: One claim per line starting with "- "
If the text contains no factual claims, return nothing.

Example:
Input: "Python is great. It was released in 1991."
Output:
- Python is great
- Python was released in 1991"""
            
            print(f"[DEBUG] Claim Extraction Input: {text[:100]}...")
            
            response = model.generate_content(prompt)
            result = response.text.strip()
            print(f"[DEBUG] Raw Model Output:\n{result}")
            
            # Ultra-Robust Line Parsing
            claims = []
            lines = result.split('\n')
            
            conversational_triggers = [
                "however,", "i don't", "please provide", "sorry, but", "i cannot", 
                "output:", "example:", "input text", "text is empty", "no verifiable",
                "there are no", "factual claims", "extract claims", "since the",
                "i am unable", "i can't", "did not found",
                "do not correct", "do not refuse", "replace pronouns", "rule", "note:"
            ]
            
            for line in lines:
                line = line.strip()
                if not line: continue
                
                # Check for conversational refusal OR prompt leakage
                lower_line = line.lower()
                if any(trigger in lower_line for trigger in conversational_triggers):
                    continue
                
                # Try removal of various bullet markers
                clean_claim = line
                if line.startswith('- '): clean_claim = line[2:]
                elif line.startswith('* '): clean_claim = line[2:]
                elif line.startswith('• '): clean_claim = line[2:]
                elif line[0].isdigit() and '. ' in line[:5]:
                    parts = line.split('. ', 1)
                    if len(parts) > 1: clean_claim = parts[1]
                
                clean_claim = clean_claim.strip()
                
                # Check validity (length > 10, not just a label)
                if len(clean_claim) > 10 and not clean_claim.lower().startswith('example'):
                    claims.append(clean_claim)
            
            # Deduplicate and filter out full-text echoes
            unique_claims = []
            seen_claims = set()
            normalized_text = text.strip().lower()
            
            for c in claims:
                norm_c = c.lower()
                
                # Filter 1: Exact match with full input
                if norm_c == normalized_text:
                    continue
                
                # Filter 2: Duplicates
                if norm_c in seen_claims:
                    continue
                
                # Filter 3: Substring check (if one claim is just another claim + more text, keep the shorter/atomic one?)
                # Actually, wait. "Paris is capital" vs "Paris is capital and Earth orbits".
                # We want ATOMIC claims. So if A contains B, we usually want B? 
                # But sometimes A is the specific one. 
                # Let's stick to simple dedupe and full-text removal for now to be safe.
                
                seen_claims.add(norm_c)
                unique_claims.append(c)
            
            # If we extracted claims, great.
            if unique_claims:
                return unique_claims
                
            print(f"[WARNING] Model returned no valid claims. Falling back to simple sentence splitting.")
            # Fallback: Use NLTK sentence tokenizer if LLM failed to produce list
            # This ensures we ALWAYS return something to be verified.
            base_claims = self.sentence_tokenizer(text)
            return [c.strip() for c in base_claims if len(c.strip()) > 10]
            
        except Exception as e:
            print(f"⚠️ CLAIM EXTRACTION FALLBACK: AI Model error {e}, using simple split.")
            return [s.strip() for s in self.sentence_tokenizer(text) if len(s.strip()) > 10]

