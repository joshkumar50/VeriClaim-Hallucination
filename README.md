# AI Hallucination and Citation Verification System (PS-03)

A production-quality full-stack web application that verifies AI-generated text claims against trusted sources using a hybrid verification approach combining lightweight LLM reasoning (Gemini 1.5 Flash) and embedding-based semantic similarity (Sentence-Transformers).

## 🚀 Features

- **Automatic Claim Extraction**: Sentence-level extraction of factual claims from AI-generated text
- **Evidence Retrieval**: Automatic retrieval from Wikipedia API and trusted sources
- **Hybrid Verification**: Combines Gemini 1.5 Flash LLM reasoning with Sentence-Transformers embedding similarity
- **Status Classification**: Three-tier verification status (Verified, Partially Verified, Hallucinated) with confidence scores
- **Professional UI**: Modern, enterprise-style interface with:
  - Color-coded text highlighting (green/yellow/red)
  - Structured verification table
  - Expandable evidence panels with citations
  - Clear explanations of verification decisions
- **Production-Ready**: Caching, fallback demo data, robust error handling, and rate limit management

## 🏗️ Architecture

### Backend (FastAPI)
- **Modular Services Architecture**:
  - `ClaimExtractor`: Extracts sentence-level claims using NLTK
  - `EvidenceRetriever`: Retrieves evidence from Wikipedia API with caching
  - `Verifier`: Hybrid verification using Gemini 1.5 Flash + Sentence-Transformers
  - `Scorer`: Assigns verification status and confidence scores

### Frontend (React + Tailwind CSS)
- **Modern SaaS-style UI** with responsive design
- **Real-time verification** with loading states
- **Interactive results** with expandable evidence panels
- **Color-coded visualization** for quick status identification

## 📋 Prerequisites

- Python 3.8+
- Node.js 16+
- npm or yarn
- Gemini API key (free tier available at [Google AI Studio](https://makersuite.google.com/app/apikey))

## 🛠️ Installation

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create a `.env` file:
```bash
cp .env.example .env
```

5. Add your Gemini API key to `.env`:
```
GEMINI_API_KEY=your_api_key_here
PORT=8000
```

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Create a `.env` file` (optional, defaults to localhost:8000):
```
REACT_APP_API_URL=http://localhost:8000
```

## 🚀 Running the Application

### Start the Backend

```bash
cd backend
source venv/bin/activate  # On Windows: venv\Scripts\activate
python main.py
```

The API will be available at `http://localhost:8000`

### Start the Frontend

In a new terminal:
```bash
cd frontend
npm start
```

The frontend will open at `http://localhost:3000`

## 📖 API Documentation

### Endpoints

#### `GET /`
Health check endpoint.

**Response:**
```json
{
  "message": "AI Hallucination Verification API",
  "version": "1.0.0"
}
```

#### `GET /health`
Health status endpoint.

**Response:**
```json
{
  "status": "healthy"
}
```

#### `POST /verify`
Verify AI-generated text claims.

**Request Body:**
```json
{
  "text": "Paris is the capital of France. The city is located on the Seine River.",
  "user_prompt": "Optional: Original user prompt"
}
```

**Response:**
```json
{
  "original_text": "Paris is the capital of France...",
  "claims": [
    {
      "claim": "Paris is the capital of France.",
      "status": "Verified",
      "confidence": 0.95,
      "evidence": [
        {
          "text": "Paris is the capital and most populous city of France.",
          "source": "Wikipedia",
          "url": "https://en.wikipedia.org/wiki/Paris",
          "relevance_score": 0.95
        }
      ],
      "explanation": "High semantic similarity indicates the claim is supported. Confidence: 95.00%.",
      "sentence_index": 0
    }
  ],
  "overall_confidence": 0.95,
  "summary": {
    "verified": 1,
    "partially_verified": 0,
    "hallucinated": 0
  }
}
```

## 🔧 Configuration

### Backend Configuration

- **GEMINI_API_KEY**: Your Google Gemini API key (required for LLM verification)
- **PORT**: Backend server port (default: 8000)

### Rate Limiting

The system includes built-in rate limiting to handle free-tier API limits:
- Gemini API: 1 request per second
- Wikipedia API: 0.5 seconds between requests

### Caching

Evidence retrieval results are cached to minimize API calls and improve performance.

### Fallback Data

The system includes demo fallback data for common topics (Paris, Einstein, Moon) to ensure functionality even when APIs are unavailable.

## 🎨 UI Features

### Color Coding
- **Green**: Verified claims (confidence ≥ 75%)
- **Yellow**: Partially verified claims (confidence 50-75%)
- **Red**: Hallucinated claims (confidence < 50%)

### Interactive Elements
- **Highlighted Text**: Original text with color-coded sentence highlights
- **Verification Table**: Detailed table with all claims and their statuses
- **Evidence Panels**: Expandable panels showing supporting evidence and citations
- **Confidence Bars**: Visual representation of confidence scores

## 🧪 Testing

### Manual Testing

1. Start both backend and frontend servers
2. Navigate to `http://localhost:3000`
3. Enter sample text or use the example buttons
4. Review verification results

### Example Test Cases

```
Test 1: "Paris is the capital of France."
Expected: Verified (high confidence)

Test 2: "The Moon is made of cheese."
Expected: Hallucinated (low confidence)

Test 3: "Albert Einstein was a physicist who developed the theory of relativity."
Expected: Verified (high confidence)
```

## 📁 Project Structure

```
hallucination-verifier/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── requirements.txt        # Python dependencies
│   ├── .env.example           # Environment variables template
│   └── services/
│       ├── __init__.py
│       ├── claim_extractor.py  # Claim extraction service
│       ├── evidence_retriever.py  # Evidence retrieval service
│       ├── verifier.py         # Hybrid verification service
│       └── scorer.py          # Scoring and status assignment
├── frontend/
│   ├── public/
│   │   └── index.html
│   ├── src/
│   │   ├── App.js             # Main React component
│   │   ├── index.js           # React entry point
│   │   ├── index.css          # Tailwind styles
│   │   └── components/
│   │       ├── Header.js
│   │       ├── VerificationInput.js
│   │       ├── VerificationResults.js
│   │       ├── HighlightedText.js
│   │       ├── VerificationTable.js
│   │       └── EvidencePanel.js
│   ├── package.json
│   ├── tailwind.config.js
│   └── postcss.config.js
└── README.md
```

## 🔒 Error Handling

The system includes comprehensive error handling:
- API failures gracefully fall back to demo data
- Individual claim verification errors don't stop the entire process
- User-friendly error messages in the UI
- Rate limit management for free-tier APIs

## 🚀 Deployment

### Backend Deployment

1. Set environment variables on your hosting platform
2. Install dependencies: `pip install -r requirements.txt`
3. Run with: `uvicorn main:app --host 0.0.0.0 --port 8000`

### Frontend Deployment

1. Build the production bundle: `npm run build`
2. Deploy the `build/` directory to your hosting platform
3. Set `REACT_APP_API_URL` to your backend URL

## 📝 License

This project is open source and available for hackathon use.

## 🤝 Contributing

This is a hackathon project. Feel free to fork and extend!

## Team Name : crack_code
## Team members :
1. k.saisri
2. ch.josh kumar
3. G.Hema sankarareddy

## 📧 Support

For issues or questions, please refer to the project documentation or create an issue in the repository.

---

**Built for PS-03 Hackathon** | Powered by Gemini 1.5 Flash & Sentence-Transformers

