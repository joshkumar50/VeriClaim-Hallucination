# Quick Start Guide

Get the AI Hallucination Verification System up and running in 5 minutes!

## Prerequisites Check

- ✅ Python 3.8+ installed
- ✅ Node.js 16+ installed
- ✅ Gemini API key (get one free at https://makersuite.google.com/app/apikey)

## Step 1: Backend Setup (2 minutes)

```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
echo GEMINI_API_KEY=your_api_key_here > .env
echo PORT=8000 >> .env

# Edit .env and add your actual Gemini API key
```

## Step 2: Start Backend (1 minute)

```bash
# Make sure you're in backend/ directory with venv activated
python main.py
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
```

## Step 3: Frontend Setup (1 minute)

Open a **new terminal window**:

```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install
```

## Step 4: Start Frontend (1 minute)

```bash
# Make sure you're in frontend/ directory
npm start
```

The browser should automatically open to `http://localhost:3000`

## Step 5: Test It!

1. In the web interface, click "Example 1" to load sample text
2. Click "Verify Claims"
3. Watch the magic happen! 🎉

## Troubleshooting

### Backend won't start
- Check that Python 3.8+ is installed: `python --version`
- Make sure virtual environment is activated
- Verify `.env` file exists with `GEMINI_API_KEY`

### Frontend won't start
- Check that Node.js is installed: `node --version`
- Try deleting `node_modules` and running `npm install` again

### API errors
- Verify your Gemini API key is correct
- Check that backend is running on port 8000
- The system will use fallback demo data if APIs are unavailable

### Port already in use
- Change `PORT=8001` in backend `.env` file
- Update frontend `.env` with `REACT_APP_API_URL=http://localhost:8001`

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check out [backend/README.md](backend/README.md) for API details
- Explore [frontend/README.md](frontend/README.md) for UI components

Happy verifying! 🚀

