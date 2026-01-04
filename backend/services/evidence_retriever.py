import wikipediaapi
import requests
from typing import List, Dict
import asyncio
import aiohttp
from functools import lru_cache
import time
from services.api_adapter import configure, embed_content as api_embed_content
import google.generativeai as genai  # Keep for reference

# Demo fallback data
DEMO_EVIDENCE = {
    "paris": [
        {
            "text": "Paris is the capital and most populous city of France.",
            "source": "Wikipedia",
            "url": "https://en.wikipedia.org/wiki/Paris",
            "relevance_score": 0.95
        },
        {
            "text": "Paris is located in northern central France, on the Seine River.",
            "source": "Wikipedia",
            "url": "https://en.wikipedia.org/wiki/Paris",
            "relevance_score": 0.90
        }
    ],
    "einstein": [
        {
            "text": "Albert Einstein was a German-born theoretical physicist who is widely held to be one of the greatest and most influential scientists of all time.",
            "source": "Wikipedia",
            "url": "https://en.wikipedia.org/wiki/Albert_Einstein",
            "relevance_score": 0.95
        },
        {
            "text": "Einstein is best known for developing the theory of relativity.",
            "source": "Wikipedia",
            "url": "https://en.wikipedia.org/wiki/Albert_Einstein",
            "relevance_score": 0.92
        }
    ],
    "moon": [
        {
            "text": "The Moon is Earth's only natural satellite.",
            "source": "Wikipedia",
            "url": "https://en.wikipedia.org/wiki/Moon",
            "relevance_score": 0.95
        },
        {
            "text": "The Moon orbits Earth at an average distance of 384,400 km.",
            "source": "Wikipedia",
            "url": "https://en.wikipedia.org/wiki/Moon",
            "relevance_score": 0.90
        }
    ]
}


class EvidenceRetriever:
    """Retrieves evidence from Wikipedia API and other trusted sources."""
    
    def __init__(self):
        import os
        self.wiki = wikipediaapi.Wikipedia(
            language='en',
            user_agent='HallucinationVerifier/1.0'
        )
        self.cache = {}
        self.rate_limit_delay = 0.3  # Reduced for faster results
        self.last_request_time = 0
        self.enable_wikipedia = True
        # NewsAPI setup
        self.news_api_key = os.getenv("NEWS_API_KEY", "")
        self.enable_news_api = False  # Temporarily disabled due to 401 error
        print(f"[INFO] NEWS API: Disabled temporarily (401 error with current key)")
        self.enable_web_search = True
        # Initialize sentence transformer placeholder (not used anymore, using Gemini)
        self.embedder_available = True
    
    async def _generate_search_queries(self, claim: str) -> List[str]:
        """Generate optimized Wikipedia search queries using Local Llama."""
        from services.api_adapter import GenerativeModel
        
        try:
            # Consistent with Verifier
            model = GenerativeModel('llama3.2')
            
            prompt = f"""Generate 3 effective Wikipedia search queries to verify this claim.
            Claim: "{claim}"
            
            Return ONLY the queries as a valid JSON list of strings.
            Example: ["Boiling point of water", "Standard sea level pressure", "Properties of gold"]
            """
            
            response = model.generate_content(prompt)
            # Robust parsing for Llama output
            text = response.text.strip()
            if '```json' in text:
                text = text.split('```json')[1].split('```')[0].strip()
            elif '```' in text:
                text = text.split('```')[1].split('```')[0].strip()
            
            import json
            queries = json.loads(text)
            return queries if isinstance(queries, list) else [claim]
        except Exception as e:
            print(f"[ERROR] Query Gen Failed: {e}")
            return [claim]
    
    async def _fetch_wikipedia_page(self, title: str) -> Dict:
        """Fetch a Wikipedia page or search for it if not found."""
        try:
            # Rate limiting
            current_time = time.time()
            time_since_last = current_time - self.last_request_time
            if time_since_last < self.rate_limit_delay:
                await asyncio.sleep(self.rate_limit_delay - time_since_last)
            
            self.last_request_time = time.time()
            
            # 1. Try direct page access first
            page = self.wiki.page(title)
            
            if page.exists():
                summary = page.summary[:1500]
                sentences = [s.strip() for s in summary.split('. ') if len(s.strip()) > 20]
                
                evidence_items = []
                for sentence in sentences[:5]:
                    evidence_items.append({
                        "text": sentence + ("." if not sentence.endswith('.') else ""),
                        "source": "Wikipedia",
                        "url": page.fullurl,
                        "relevance_score": 0.90
                    })
                
                if evidence_items:
                    return {"success": True, "evidence": evidence_items}
            
            # 2. If direct page fails, use Search API via requests
            # (wikipediaapi doesn't have a search method)
            search_url = "https://en.wikipedia.org/w/api.php"
            params = {
                "action": "query",
                "list": "search",
                "srsearch": title,
                "format": "json",
                "srlimit": 3
            }
            
            # Use synchronous requests for stability
            try:
                response = requests.get(search_url, params=params, timeout=5)
                if response.status_code == 200:
                    data = response.json()
                    search_results = data.get("query", {}).get("search", [])
                    
                    all_evidence = []
                    for result in search_results:
                        res_title = result.get("title")
                        res_page = self.wiki.page(res_title)
                        if res_page.exists():
                            res_summary = res_page.summary[:1000]
                            res_sentences = [s.strip() for s in res_summary.split('. ') if len(s.strip()) > 20]
                            for sentence in res_sentences[:3]:
                                all_evidence.append({
                                    "text": sentence + ("." if not sentence.endswith('.') else ""),
                                    "source": "Wikipedia",
                                    "url": res_page.fullurl,
                                    "relevance_score": 0.85
                                })
                    
                    if all_evidence:
                        return {"success": True, "evidence": all_evidence}
            except Exception as req_err:
                print(f"[ERROR] Wikipedia Search API failed: {req_err}")
                            
        except Exception as e:
            print(f"[ERROR] Wikipedia Fetch/Search failed for '{title}': {str(e)}")
        
        return {"success": False, "evidence": []}
    


    def _calculate_relevance(self, claim: str, evidence_text: str) -> float:
        """Calculate semantic relevance between claim and evidence using local embeddings."""
        import numpy as np
        from services.api_adapter import embed_content
        
        try:
            # Use local embeddings via adapter (Sentence Transformers)
            result = embed_content(
                model="local",
                content=[claim, evidence_text]
            )
            
            embeddings = result['embedding']
            v1 = np.array(embeddings[0])
            v2 = np.array(embeddings[1])
            
            # Cosine similarity
            norm1 = np.linalg.norm(v1)
            norm2 = np.linalg.norm(v2)
            if norm1 == 0 or norm2 == 0:
                return 0.0
                
            similarity = np.dot(v1, v2) / (norm1 * norm2)
            return float(similarity)
            
        except Exception as e:
            print(f"[ERROR] Relevance calculation failed: {e}")
            return 0.5
    
    def _filter_relevant_evidence(self, claim: str, evidence_list: List[Dict], min_relevance: float = 0.3) -> List[Dict]:
        """Filter and rank evidence by relevance to the claim."""
        if not evidence_list:
            return []
        
        # Calculate relevance for each evidence item
        for ev in evidence_list:
            if 'relevance_score' not in ev or ev.get('relevance_score', 0) < 0.5:
                # Recalculate relevance using semantic similarity
                text = ev.get('text', '')
                if text:
                    semantic_relevance = self._calculate_relevance(claim, text)
                    # Combine with existing relevance score
                    existing_score = ev.get('relevance_score', 0.5)
                    ev['relevance_score'] = max(existing_score, semantic_relevance * 0.9)
        
        # Filter by minimum relevance
        filtered = [ev for ev in evidence_list if ev.get('relevance_score', 0) >= min_relevance]
        
        # Sort by relevance score (highest first)
        filtered.sort(key=lambda x: x.get('relevance_score', 0), reverse=True)
        
        return filtered
    
    async def retrieve_evidence(self, claim: str) -> List[Dict]:
        """
        Retrieve evidence from multiple sources in parallel for speed.
        Uses caching and filters by relevance.
        """
        # Check cache first
        cache_key = claim.lower()[:100]
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        # Extract keywords/queries
        keywords = await self._generate_search_queries(claim)
        print(f"[INFO] Search Queries for '{claim[:30]}...': {keywords}")
        
        # Run all evidence sources in parallel for speed with timeout
        tasks = []
        
        # Wikipedia tasks (limit to 2 for speed)
        if self.enable_wikipedia and keywords:
            for keyword in keywords[:2]:  # Limit to top 2 for speed
                tasks.append(self._fetch_wikipedia_page(keyword))
        
        # Execute all tasks in parallel with timeout
        try:
            results = await asyncio.wait_for(
                asyncio.gather(*tasks, return_exceptions=True), 
                timeout=8.0  # 8 second timeout
            )
        except asyncio.TimeoutError:
            results = []
            
        # Collect evidence from all sources
        evidence = []
        for result in results:
            if isinstance(result, dict) and result.get("success"):
                evidence.extend(result.get("evidence", []))
            elif isinstance(result, list):
                evidence.extend(result)
                
        # FALLBACK: If smart queries yielded no evidence, try simple regex keywords
        if not evidence:
            print("[INFO] Smart search failed, falling back to regex keywords...")
            fallback_keywords = self._extract_keywords_regex(claim)
            fallback_tasks = [self._fetch_wikipedia_page(kw) for kw in fallback_keywords[:2]]
            try:
                fallback_results = await asyncio.wait_for(
                    asyncio.gather(*fallback_tasks, return_exceptions=True),
                    timeout=5.0
                )
                for result in fallback_results:
                     if isinstance(result, dict) and result.get("success"):
                        evidence.extend(result.get("evidence", []))
            except:
                pass

        # Filter and rank by relevance
        evidence = self._filter_relevant_evidence(claim, evidence, min_relevance=0.25)
        
        # Limit to top 6 most relevant items for speed
        evidence = evidence[:6]
        
        # If no evidence found, use demo data
        if not evidence:
            claim_lower = claim.lower()
            for key, demo_evidence in DEMO_EVIDENCE.items():
                if key in claim_lower:
                    evidence = demo_evidence
                    break
        
        # Cache the result (even if empty, to avoid repeated failed lookups)
        self.cache[cache_key] = evidence
        
        return evidence
        
        # NewsAPI task (add it back)
    
    def _extract_keywords_regex(self, claim: str) -> List[str]:
        """Fallback regex-based keyword extraction."""
        import re
        stop_words = {'the', 'a', 'an', 'this', 'that', 'these', 'those', 'is', 'are', 'was', 'were', 
                     'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
                     'of', 'in', 'on', 'at', 'to', 'for', 'with', 'by', 'from', 'as', 'about', 'present'}
        keywords = []
        
        # 1. Extract Capitalized Phrases (Potential Entities)
        capitalized_phrases = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)+\b', claim)
        for phrase in capitalized_phrases:
            if phrase.lower() not in stop_words:
                keywords.append(phrase)
                
        # 2. Extract Single Proper Nouns if no phrases
        if not keywords:
             words = claim.split()
             for word in words:
                 clean = word.strip('.,!?;:')
                 if clean and clean[0].isupper() and clean.lower() not in stop_words:
                     keywords.append(clean)
                     
        return list(set(keywords))[:3]
    
    async def _search_related_entities(self, claim: str, keywords: List[str]) -> List[Dict]:
        """Search for related entities using Wikipedia's search API."""
        if not keywords:
            return []
        
        try:
            # Use Wikipedia search to find related pages
            for keyword in keywords[:2]:
                search_results = self.wiki.search(keyword, results=2)
                if search_results:
                    for result_title in search_results:
                        if result_title.lower() != keyword.lower():  # Avoid duplicates
                            page = self.wiki.page(result_title)
                            if page.exists() and page.summary:
                                summary = page.summary[:500]
                                sentences = summary.split('. ')
                                evidence_items = []
                                for sentence in sentences[:2]:
                                    sentence = sentence.strip()
                                    if sentence and len(sentence) > 30:
                                        evidence_items.append({
                                            "text": sentence + ("." if not sentence.endswith('.') else ""),
                                            "source": "Wikipedia (Related)",
                                            "url": page.fullurl,
                                            "relevance_score": 0.70
                                        })
                                if evidence_items:
                                    return evidence_items
        except:
            pass
        
        return []
    
    async def _search_duckduckgo(self, claim: str, keywords: List[str]) -> List[Dict]:
        """Search DuckDuckGo for additional evidence (no API key required)."""
        if not keywords:
            return []
        
        try:
            import urllib.parse
            # Use the first keyword or a combination
            search_query = keywords[0] if keywords else claim[:50]
            encoded_query = urllib.parse.quote(search_query)
            
            # DuckDuckGo Instant Answer API
            search_url = f"https://api.duckduckgo.com/?q={encoded_query}&format=json&no_html=1&skip_disambig=1"
            
            async with aiohttp.ClientSession() as session:
                async with session.get(search_url, timeout=aiohttp.ClientTimeout(total=3)) as response:
                    if response.status == 200:
                        data = await response.json()
                        evidence_items = []
                        
                        # Extract Abstract (if available)
                        if data.get("AbstractText"):
                            evidence_items.append({
                                "text": data["AbstractText"],
                                "source": "DuckDuckGo",
                                "url": data.get("AbstractURL", ""),
                                "relevance_score": 0.75
                            })
                        
                        # Extract Answer (if available)
                        if data.get("Answer"):
                            evidence_items.append({
                                "text": data["Answer"],
                                "source": "DuckDuckGo",
                                "url": data.get("AbstractURL", ""),
                                "relevance_score": 0.70
                            })
                        
                        # Extract Related Topics
                        for topic in data.get("RelatedTopics", [])[:2]:
                            if isinstance(topic, dict) and topic.get("Text"):
                                evidence_items.append({
                                    "text": topic["Text"],
                                    "source": "DuckDuckGo",
                                    "url": topic.get("FirstURL", ""),
                                    "relevance_score": 0.65
                                })
                        
                        return evidence_items
        except Exception as e:
            # Silently fail - web search is optional
            pass
        
        return []

