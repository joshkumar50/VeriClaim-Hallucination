import React from 'react';

function HighlightedText({ text, claims }) {
  // Create a map of claim text to status
  const claimMap = new Map();
  claims.forEach(claim => {
    claimMap.set(claim.claim.toLowerCase().trim(), claim.status);
  });

  // Split text into sentences and highlight
  const sentences = text.split(/([.!?]+)/);
  const highlightedParts = [];

  sentences.forEach((sentence, idx) => {
    const trimmed = sentence.trim().toLowerCase();
    let status = null;

    // Check if this sentence matches any claim
    for (const [claimText, claimStatus] of claimMap.entries()) {
      if (trimmed.includes(claimText) || claimText.includes(trimmed)) {
        status = claimStatus;
        break;
      }
    }

    if (status) {
      let className = '';
      switch (status) {
        case 'Verified':
          className = 'bg-green-500/20 text-green-300 border-l-2 border-green-500 px-2 py-0.5 rounded ml-1';
          break;
        case 'Partially Verified':
          className = 'bg-yellow-500/20 text-yellow-300 border-l-2 border-yellow-500 px-2 py-0.5 rounded ml-1';
          break;
        case 'Hallucinated':
          className = 'bg-red-500/20 text-red-300 border-l-2 border-red-500 px-2 py-0.5 rounded ml-1';
          break;
        case 'Insufficient Evidence':
          className = 'bg-slate-500/20 text-slate-300 border-l-2 border-slate-500 px-2 py-0.5 rounded ml-1';
          break;
        default:
          className = 'text-gray-400';
          break;
      }
      highlightedParts.push(
        <span key={idx} className={className}>
          {sentence}
        </span>
      );
    } else {
      highlightedParts.push(
        <span key={idx} className="text-gray-700">
          {sentence}
        </span>
      );
    }
  });

  return (
    <div className="prose max-w-none">
      <p className="text-base leading-relaxed whitespace-pre-wrap">
        {highlightedParts}
      </p>
      <div className="mt-6 flex flex-wrap gap-4 text-xs font-semibold uppercase tracking-widest opacity-80">
        <span className="flex items-center text-green-400">
          <span className="w-2 h-2 bg-green-500 rounded-full mr-2 shadow-[0_0_8px_rgba(34,197,94,0.6)]"></span>
          Verified
        </span>
        <span className="flex items-center text-yellow-400">
          <span className="w-2 h-2 bg-yellow-500 rounded-full mr-2 shadow-[0_0_8px_rgba(234,179,8,0.6)]"></span>
          Partial
        </span>
        <span className="flex items-center text-red-400">
          <span className="w-2 h-2 bg-red-500 rounded-full mr-2 shadow-[0_0_8px_rgba(239,68,68,0.6)]"></span>
          Hallucinated
        </span>
        <span className="flex items-center text-slate-400">
          <span className="w-2 h-2 bg-slate-500 rounded-full mr-2 shadow-[0_0_8px_rgba(100,116,139,0.6)]"></span>
          Insufficient
        </span>
      </div>
    </div>
  );
}

export default HighlightedText;

