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
          className = 'bg-green-100 text-green-900 border-l-4 border-green-500 px-2 py-1 rounded';
          break;
        case 'Partially Verified':
          className = 'bg-yellow-100 text-yellow-900 border-l-4 border-yellow-500 px-2 py-1 rounded';
          break;
        case 'Hallucinated':
          className = 'bg-red-100 text-red-900 border-l-4 border-red-500 px-2 py-1 rounded';
          break;
        default:
          className = 'text-gray-700';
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
      <div className="mt-4 flex flex-wrap gap-2 text-sm">
        <span className="inline-flex items-center px-2 py-1 rounded bg-green-100 text-green-800">
          <span className="w-2 h-2 bg-green-500 rounded-full mr-2"></span>
          Verified
        </span>
        <span className="inline-flex items-center px-2 py-1 rounded bg-yellow-100 text-yellow-800">
          <span className="w-2 h-2 bg-yellow-500 rounded-full mr-2"></span>
          Partially Verified
        </span>
        <span className="inline-flex items-center px-2 py-1 rounded bg-red-100 text-red-800">
          <span className="w-2 h-2 bg-red-500 rounded-full mr-2"></span>
          Hallucinated
        </span>
      </div>
    </div>
  );
}

export default HighlightedText;

