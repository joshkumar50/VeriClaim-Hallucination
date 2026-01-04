# Frontend Documentation

## Overview

React-based frontend with Tailwind CSS for a modern, professional UI.

## Components

### App.js
Main application component that orchestrates verification flow.

### Header.js
Application header with branding.

### VerificationInput.js
Text input component with example buttons.

### VerificationResults.js
Main results display component with summary cards.

### HighlightedText.js
Displays original text with color-coded sentence highlights.

### VerificationTable.js
Structured table showing all claims and their verification status.

### EvidencePanel.js
Expandable panel showing detailed evidence and citations for a claim.

## Styling

Uses Tailwind CSS with custom color scheme:
- Verified: Green (`bg-green-100`, `text-green-800`)
- Partially Verified: Yellow (`bg-yellow-100`, `text-yellow-800`)
- Hallucinated: Red (`bg-red-100`, `text-red-800`)

## Configuration

Set `REACT_APP_API_URL` in `.env` to point to your backend (defaults to `http://localhost:8000`).

## Running

```bash
npm start
```

Development server runs on `http://localhost:3000`

## Building for Production

```bash
npm run build
```

Outputs to `build/` directory.

