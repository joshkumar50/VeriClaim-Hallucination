import React, { useState } from 'react';

function VerificationInput({ onVerify, loading }) {
  const [text, setText] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (text.trim()) {
      onVerify(text);
    }
  };

  const exampleTexts = [
    "Paris is the capital of France. The city is located on the Seine River.",
    "Albert Einstein developed the theory of relativity. He was born in Germany in 1879.",
    "The Moon orbits Earth at an average distance of 384,400 kilometers.",
  ];

  const loadExample = (example) => {
    setText(example);
  };

  return (
    <div className="glass-panel p-8">
      <form onSubmit={handleSubmit}>
        <label htmlFor="text-input" className="block text-sm font-semibold text-slate-300 mb-3 uppercase tracking-wider">
          Enter AI-generated text to verify
        </label>
        <textarea
          id="text-input"
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="Paste or type the AI-generated text you want to verify..."
          className="w-full h-48 px-4 py-4 glass-input rounded-xl resize-none mb-6"
          disabled={loading}
        />
        <div className="flex items-center justify-between">
          <div className="flex space-x-2">
            <span className="text-xs text-slate-400 self-center mr-2">Quick examples:</span>
            {exampleTexts.map((example, idx) => (
              <button
                key={idx}
                type="button"
                onClick={() => loadExample(example)}
                className="text-xs px-3 py-1.5 bg-white/5 hover:bg-white/10 border border-white/10 rounded-lg text-slate-300 transition"
                disabled={loading}
              >
                Example {idx + 1}
              </button>
            ))}
          </div>
          <button
            type="submit"
            disabled={!text.trim() || loading}
            className="px-8 py-3 glass-button rounded-xl disabled:opacity-50 disabled:cursor-not-allowed transition font-bold tracking-wide"
          >
            {loading ? (
              <span className="flex items-center">
                <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                Verifying...
              </span>
            ) : 'Verify Claims'}
          </button>
        </div>
      </form>
    </div>
  );
}

export default VerificationInput;

