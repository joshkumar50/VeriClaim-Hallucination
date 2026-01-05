import React, { useState } from 'react';
import HighlightedText from './HighlightedText';
import VerificationTable from './VerificationTable';
import EvidencePanel from './EvidencePanel';

function VerificationResults({ results }) {
  const [expandedClaim, setExpandedClaim] = useState(null);

  const getStatusColor = (status) => {
    switch (status) {
      case 'Verified':
        return 'glass-tag-verified';
      case 'Partially Verified':
        return 'glass-tag-partial';
      case 'Hallucinated':
        return 'glass-tag-hallucinated';
      case 'Insufficient Evidence':
        return 'glass-tag-insufficient';
      default:
        return 'bg-slate-700/50 text-slate-400 border border-slate-600/50';
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'Verified':
        return '✓';
      case 'Partially Verified':
        return '⚠';
      case 'Hallucinated':
        return '✗';
      default:
        return '?';
    }
  };

  return (
    <div className="mt-8 space-y-8 animate-fade-in-up">
      {/* Summary Card */}
      <div className="glass-panel p-6">
        <h2 className="text-2xl font-bold text-white mb-6 border-b border-white/10 pb-2">Verification Summary</h2>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
          <div className="glass-panel bg-green-500/10 p-5 text-center">
            <div className="text-4xl font-extrabold text-green-300">{results.summary.verified}</div>
            <div className="text-sm font-medium text-green-200/70 mt-1 uppercase tracking-wider">Verified</div>
          </div>
          <div className="glass-panel bg-yellow-500/10 p-5 text-center">
            <div className="text-4xl font-extrabold text-yellow-300">{results.summary.partially_verified}</div>
            <div className="text-sm font-medium text-yellow-200/70 mt-1 uppercase tracking-wider">Partially</div>
          </div>
          <div className="glass-panel bg-red-500/10 p-5 text-center">
            <div className="text-4xl font-extrabold text-red-300">{results.summary.hallucinated}</div>
            <div className="text-sm font-medium text-red-200/70 mt-1 uppercase tracking-wider">Hallucinated</div>
          </div>
          <div className="glass-panel bg-blue-500/10 p-5 text-center relative overflow-hidden">
            <div className="absolute inset-0 bg-gradient-to-br from-blue-500/20 to-purple-500/20 opacity-50"></div>
            <div className="text-4xl font-extrabold text-blue-300 relative z-10">{(results.overall_confidence * 100).toFixed(1)}%</div>
            <div className="text-sm font-medium text-blue-200/70 mt-1 uppercase tracking-wider relative z-10">Confidence</div>
          </div>
        </div>
      </div>

      {/* Highlighted Text */}
      <div className="glass-panel p-6">
        <h2 className="text-2xl font-bold text-white mb-6 border-b border-white/10 pb-2">Analysis</h2>
        <HighlightedText text={results.original_text} claims={results.claims} />
      </div>

      {/* Verification Table */}
      <div className="glass-panel p-6">
        <h2 className="text-2xl font-bold text-white mb-6 border-b border-white/10 pb-2">Detailed Results</h2>
        <VerificationTable
          claims={results.claims}
          expandedClaim={expandedClaim}
          setExpandedClaim={setExpandedClaim}
          getStatusColor={getStatusColor}
          getStatusIcon={getStatusIcon}
        />
      </div>

      {/* Evidence Panels */}
      {expandedClaim !== null && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-md overflow-y-auto" onClick={() => setExpandedClaim(null)}>
          <div className="w-full max-w-3xl my-auto relative" onClick={e => e.stopPropagation()}>
            <EvidencePanel
              claim={results.claims[expandedClaim]}
              onClose={() => setExpandedClaim(null)}
            />
          </div>
        </div>
      )}
    </div>
  );
}

export default VerificationResults;
