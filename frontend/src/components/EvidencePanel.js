import React from 'react';

function EvidencePanel({ claim, onClose }) {
  return (
    <div className="glass-panel p-6 border border-white/30 shadow-2xl bg-slate-900/90 max-h-[85vh] overflow-y-auto custom-scrollbar flex flex-col">
      <div className="flex items-center justify-between mb-6 border-b border-white/10 pb-4">
        <h3 className="text-xl font-bold text-white">Verification Details</h3>
        <button
          onClick={onClose}
          className="text-slate-400 hover:text-white transition text-2xl font-light"
        >
          ×
        </button>
      </div>

      <div className="mb-6">
        <h4 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">Claim</h4>
        <p className="text-white bg-white/5 p-4 rounded-lg border border-white/10">{claim.claim}</p>
      </div>

      <div className="mb-6">
        <h4 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">Status</h4>
        <div className="flex items-center space-x-4">
          <span className={`inline-flex items-center px-4 py-2 rounded-lg text-sm font-bold border ${claim.status === 'Verified'
            ? 'bg-green-500/20 text-green-300 border-green-500/30'
            : claim.status === 'Partially Verified'
              ? 'bg-yellow-500/20 text-yellow-300 border-yellow-500/30'
              : 'bg-red-500/20 text-red-300 border-red-500/30'
            }`}>
            {claim.status}
          </span>
          <span className="text-sm text-slate-300">
            Confidence: <strong className="text-white">{(claim.confidence * 100).toFixed(1)}%</strong>
          </span>
        </div>
      </div>

      <div className="mb-6">
        <h4 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">AI Explanation</h4>
        <div className="glass-panel bg-blue-500/5 p-4 rounded-lg text-sm leading-relaxed text-slate-200 border-blue-500/20">
          <div className="flex items-start">
            <span className="mr-2 text-xl">💡</span>
            <span>{claim.explanation}</span>
          </div>
        </div>
      </div>

      <div>
        <h4 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-3">
          Wikipedia Evidence ({claim.evidence.length})
        </h4>
        <div className="space-y-3 max-h-60 overflow-y-auto pr-2 custom-scrollbar">
          {claim.evidence.map((ev, idx) => (
            <div key={idx} className="bg-black/20 border border-white/5 rounded-lg p-4 hover:border-white/20 transition group">
              <div className="flex items-start justify-between mb-2">
                <div className="flex items-center space-x-2">
                  <span className="text-xs font-medium text-slate-300 bg-white/10 px-2 py-1 rounded">
                    {ev.source}
                  </span>
                  {ev.relevance_score > 0 && (
                    <span className="text-xs text-slate-500">
                      Match: {(ev.relevance_score * 100).toFixed(0)}%
                    </span>
                  )}
                </div>
              </div>
              <p className="text-slate-300 text-sm mb-3 font-light leading-relaxed">{ev.text}</p>
              {ev.url && (
                <a
                  href={ev.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-blue-400 hover:text-blue-300 text-xs font-medium inline-flex items-center group-hover:underline"
                >
                  View Source ↗
                </a>
              )}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

export default EvidencePanel;
