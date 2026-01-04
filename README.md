# VeriClaim: AI Hallucination & Citation Verification System

## 1️⃣ Problem Statement
**PS-03: AI Hallucination and Citation Verification System**
Large Language Models (LLMs) often generate "hallucinations"—plausible but factually incorrect statements. For high-stakes decisions, manually verifying every claim is inefficient. **VeriClaim** automates this by decomposing complex text into atomic claims and cross-referencing them with real-time, authoritative Wikipedia evidence.

## 2️⃣ Project Name
**VeriClaim** (AI Hallucination & Citation Verification System)

## 3️⃣ Team Name
**crack_code**

**Team Members**:
1. k.saisri
2. ch.josh kumar
3. G.Hema sankarareddy

## 4️⃣ Deployed Link
*Local-First Enterprise Solution (Ollama Integrated)*

## 5️⃣ 2-Minute Demonstration Video Link
[Watch the Demonstration Video](https://drive.google.com/file/d/1b6l5oThsxR06nsfI-GADxaexxEgnKAhT/view?usp=drivesdk) 

## 6️⃣ PPT Link
[Download Project Presentation](https://docs.google.com/presentation/d/1HV68Kfr_oljqWBA88wZUZAtOUMgRngLq/edit?usp=drivesdk&ouid=105968882836961082915&rtpof=true&sd=true)

---

## ✅ Project Overview
**VeriClaim** is a next-generation, privacy-focused hallucination detection tool. Unlike cloud-based alternatives, it runs **completely locally**, ensuring that your data never leaves your infrastructure. 

### Key Technical Pillars:
- **Atomic Deconstruction**: Uses Llama 3.2 to break down paragraphs into individual, verifiable factual claims.
- **Context-Aware Pronoun Resolution**: Resolves ambiguous subjects (e.g., "He", "It") into specific named entities using deep context analysis.
- **Wikipedia Evidence Pipeline**: A deterministic retrieval engine that fetches live data from Wikipedia to support or debunk claims.
- **Hybrid Semantic Scoring**: Combines LLM reasoning with local Sentence-Transformers embeddings to provide a high-confidence verification status (Verified, Partially Verified, or Hallucinated).

## ✅ Setup & Installation Instructions

### System Requirements
- **Python**: 3.8 or higher
- **Node.js**: 16.x or higher
- **Ollama**: [Required] [Download here](https://ollama.com/).

### 1. Model Preparation
VeriClaim relies on the high-performance Llama 3.2 model.
```bash
ollama pull llama3.2
```

### 2. Backend Installation
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: .\venv\Scripts\activate
pip install -r requirements.txt
python main.py
```
*Port: 8001*

### 3. Frontend Installation
```bash
cd frontend
npm install
npm start
```
*Port: 3000*

## ✅ Usage Instructions
1. **Input**: Paste any AI-generated text or a suspicious paragraph into the dashboard.
2. **Process**: Click **Verify Claims**. The system will highlight the text in real-time as it processes.
3. **Analyze**: Use the **Color-Coded Status** to identify risks:
   - 🟢 **Verified**: Supported by Wikipedia evidence.
   - 🟡 **Partially Verified**: Some context is missing or slightly unaligned.
   - 🔴 **Hallucinated**: Directly contradicted by authoritative facts.
4. **Drill Down**: Click **"View Details"** on any claim to see the exact Wikipedia source snippet used for verification.

## ✅ Relevant Screenshots

### 1. Robust Hallucination Detection
![Hallucination Example](backend/screenshots/hallucination_detect.png)
*VeriClaim identifying multiple false claims and providing contradictory evidence snippets.*

### 2. High-Confidence Verification
![Verification Example 1](backend/screenshots/verification_success1.png)
*System successfully resolving complex historical facts with a 98% confidence score.*

### 3. Contextual Pronoun Resolution
![Verification Example 2](backend/screenshots/verification_success2.png)
*Demonstrating the live proofs.*

---

### Why VeriClaim?
- **Privacy First**: 100% local processing. No API keys, no data leaks.
- **Transparency**: Every decision is linked to a transparent Wikipedia source.
- **Speed**: Optimized for **Parallel Llama Inference** (async processing of all claims simultaneously).

**Developer Contact**: [chittetijoshkumar@gmail.com](mailto:chittetijoshkumar@gmail.com)

**Built for PS-03 Hackathon** 🚀
