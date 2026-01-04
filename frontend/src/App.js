import React, { useState } from 'react';
import axios from 'axios';
import VerificationInput from './components/VerificationInput';
import VerificationResults from './components/VerificationResults';
import Header from './components/Header';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://127.0.0.1:8001';

// Configure axios with timeout and better error handling
// Configure axios with timeout and better error handling
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 120000, // 120 seconds for slower local models
  headers: {
    'Content-Type': 'application/json',
  },
});

function App() {
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleVerify = async (text) => {
    setLoading(true);
    setError(null);
    setResults(null);

    try {
      const response = await apiClient.post('/verify', {
        text: text,
      });

      setResults(response.data);
    } catch (err) {
      console.error('Verification error:', err);
      if (err.code === 'ECONNABORTED') {
        setError('Request timed out. The verification is taking too long. Please try again.');
      } else if (err.message === 'Network Error' || err.code === 'ERR_NETWORK' || !err.response) {
        setError('Cannot connect to backend server. Please make sure the backend is running on http://127.0.0.1:8001');
      } else if (err.response) {
        setError(err.response.data?.detail || err.response.statusText || 'Verification failed');
      } else {
        setError(err.message || 'Verification failed. Please check your connection.');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen text-slate-200">
      <Header />
      <div className="container mx-auto px-4 py-8 max-w-6xl">
        <div className="mb-12 text-center">
          <h1 className="text-5xl font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-blue-300 via-purple-300 to-pink-300 mb-6 drop-shadow-lg leading-tight">
            AI Hallucination Verification
          </h1>
          <p className="text-lg text-slate-300 max-w-2xl mx-auto font-light leading-relaxed">
            Verify AI-generated text claims using <span className="text-blue-300 font-semibold">deterministic Wikipedia evidence</span> and semantic analysis.
          </p>
        </div>

        <VerificationInput onVerify={handleVerify} loading={loading} />

        {error && (
          <div className="mt-8 glass-panel border-l-4 border-l-red-500 p-4 flex items-start">
            <div className="flex-shrink-0">
              <svg className="h-5 w-5 text-red-400" viewBox="0 0 20 20" fill="currentColor">
                <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
              </svg>
            </div>
            <div className="ml-3">
              <h3 className="text-sm font-medium text-red-300">Verification Error</h3>
              <div className="text-sm text-red-200 mt-1">{error}</div>
            </div>
          </div>
        )}

        {results && <VerificationResults results={results} />}
      </div>
    </div>
  );
}

export default App;
