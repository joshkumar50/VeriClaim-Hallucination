# System Architecture

## Overview

The AI Hallucination Verification System uses a modular, service-oriented architecture with a clear separation between backend API services and frontend presentation layer.

## System Flow

```
User Input (Text)
    ↓
Frontend (React)
    ↓
Backend API (FastAPI)
    ↓
Claim Extractor → [Claims]
    ↓
For each Claim:
    ├─→ Evidence Retriever → [Evidence from Wikipedia]
    ├─→ Verifier (Hybrid)
    │   ├─→ Gemini 1.5 Flash (Reasoning)
    │   └─→ Sentence-Transformers (Embeddings)
    └─→ Scorer → [Status + Confidence]
    ↓
Results Aggregation
    ↓
Frontend Display
```

## Backend Architecture

### FastAPI Application (`main.py`)
- RESTful API endpoints
- Request/response models using Pydantic
- CORS middleware for frontend communication
- Error handling and validation

### Service Layer

#### 1. ClaimExtractor (`services/claim_extractor.py`)
**Purpose**: Extract factual claims from text at sentence level

**Technology**: NLTK sentence tokenization

**Process**:
1. Tokenize text into sentences
2. Filter out questions, exclamations, and filler text
3. Return list of claim sentences

**Output**: `List[str]` - List of claim sentences

#### 2. EvidenceRetriever (`services/evidence_retriever.py`)
**Purpose**: Retrieve supporting evidence from trusted sources

**Technology**: 
- Wikipedia API (wikipedia-api library)
- aiohttp for async requests
- LRU caching for performance

**Process**:
1. Extract keywords from claim (proper nouns, entities)
2. Search Wikipedia for relevant pages
3. Extract summary sentences as evidence
4. Cache results
5. Fallback to demo data if APIs unavailable

**Output**: `List[Dict]` - Evidence items with text, source, URL, relevance score

**Features**:
- Rate limiting (0.5s between requests)
- Caching to minimize API calls
- Fallback demo data for common topics

#### 3. Verifier (`services/verifier.py`)
**Purpose**: Verify claims against evidence using hybrid approach

**Technology**:
- Google Gemini 1.5 Flash (LLM reasoning)
- Sentence-Transformers all-MiniLM-L6-v2 (embedding similarity)
- scikit-learn for cosine similarity

**Hybrid Approach**:
1. **Gemini Verification** (60% weight):
   - Sends claim + evidence to Gemini
   - Gets structured JSON response with verification reasoning
   - Provides interpretable explanations

2. **Embedding Verification** (40% weight):
   - Encodes claim and evidence into embeddings
   - Calculates cosine similarity
   - Provides quantitative similarity scores

3. **Combination**:
   - Weighted average of confidence scores
   - Uses Gemini's verification status when available
   - Falls back to embedding-based when Gemini unavailable

**Output**: `Dict` with verified status, confidence, reasoning

**Features**:
- Rate limiting for free-tier APIs
- Graceful fallback when APIs unavailable
- Demo verification data for testing

#### 4. Scorer (`services/scorer.py`)
**Purpose**: Assign final verification status and format results

**Process**:
1. Takes verification result and evidence
2. Applies thresholds:
   - Verified: confidence ≥ 0.75
   - Partially Verified: 0.50 ≤ confidence < 0.75
   - Hallucinated: confidence < 0.50
3. Formats evidence with relevance scores
4. Generates explanation text

**Output**: `Dict` with status, confidence, evidence, explanation

## Frontend Architecture

### React Application Structure

```
App.js (Main)
├─ Header.js
├─ VerificationInput.js
└─ VerificationResults.js
    ├─ HighlightedText.js
    ├─ VerificationTable.js
    └─ EvidencePanel.js
```

### Component Responsibilities

#### App.js
- Main application orchestrator
- Manages verification state
- Handles API communication
- Error state management

#### VerificationInput.js
- Text input with validation
- Example text buttons
- Submit handling

#### VerificationResults.js
- Results layout and summary
- Coordinates child components
- Manages expanded claim state

#### HighlightedText.js
- Displays original text
- Color-codes sentences by verification status
- Legend for status colors

#### VerificationTable.js
- Structured table of all claims
- Status badges
- Confidence bars
- Expand/collapse actions

#### EvidencePanel.js
- Detailed claim information
- Evidence list with citations
- Expandable/collapsible
- Source links

### Styling

**Tailwind CSS** with custom configuration:
- Color scheme: Green (Verified), Yellow (Partially Verified), Red (Hallucinated)
- Responsive design
- Modern SaaS aesthetic
- Professional typography

## Data Flow

### Request Flow
1. User enters text in frontend
2. Frontend sends POST to `/verify` endpoint
3. Backend extracts claims
4. For each claim:
   - Retrieve evidence
   - Verify claim
   - Score verification
5. Aggregate results
6. Return JSON response
7. Frontend displays results

### Response Structure
```json
{
  "original_text": "...",
  "claims": [
    {
      "claim": "...",
      "status": "Verified|Partially Verified|Hallucinated",
      "confidence": 0.0-1.0,
      "evidence": [...],
      "explanation": "...",
      "sentence_index": 0
    }
  ],
  "overall_confidence": 0.0-1.0,
  "summary": {
    "verified": 0,
    "partially_verified": 0,
    "hallucinated": 0
  }
}
```

## Performance Optimizations

1. **Caching**: Evidence retrieval results cached to minimize API calls
2. **Rate Limiting**: Built-in delays to respect free-tier API limits
3. **Async Operations**: Non-blocking I/O for API calls
4. **Fallback Data**: Demo data ensures functionality even when APIs unavailable
5. **Batch Processing**: Claims processed sequentially to manage rate limits

## Error Handling

### Backend
- Individual claim failures don't stop entire verification
- Graceful degradation to fallback data
- Clear error messages in API responses
- HTTP status codes for different error types

### Frontend
- Loading states during verification
- Error messages displayed to user
- Graceful handling of API failures
- Retry mechanisms

## Security Considerations

1. **API Keys**: Stored in environment variables, never committed
2. **CORS**: Configured for development (should be restricted in production)
3. **Input Validation**: Pydantic models validate all inputs
4. **Rate Limiting**: Prevents API abuse

## Scalability

### Current Limitations
- Single-threaded processing (claims processed sequentially)
- In-memory caching (not persistent)
- No database for evidence storage

### Future Enhancements
- Parallel claim processing
- Redis for distributed caching
- Database for evidence persistence
- Queue system for async processing
- Multiple evidence source integration

## Technology Stack

### Backend
- **FastAPI**: Modern Python web framework
- **Pydantic**: Data validation
- **NLTK**: Natural language processing
- **Google Gemini API**: LLM reasoning
- **Sentence-Transformers**: Embedding generation
- **Wikipedia API**: Evidence retrieval
- **Uvicorn**: ASGI server

### Frontend
- **React**: UI framework
- **Tailwind CSS**: Styling
- **Axios**: HTTP client
- **Create React App**: Build tooling

## Deployment Considerations

### Backend
- Requires Python 3.8+
- Environment variables for API keys
- Port configuration
- Can be containerized with Docker

### Frontend
- Static build can be served from any web server
- Environment variable for API URL
- Can be deployed to CDN or static hosting

---

This architecture provides a solid foundation for a hackathon project while maintaining production-quality code structure and practices.

