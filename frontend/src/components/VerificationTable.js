import React from 'react';

function VerificationTable({ claims, expandedClaim, setExpandedClaim, getStatusColor, getStatusIcon }) {
  return (
    <div className="overflow-x-auto rounded-xl border border-white/10">
      <table className="min-w-full divide-y divide-white/10">
        <thead className="bg-white/5">
          <tr>
            <th className="px-6 py-4 text-left text-xs font-semibold text-slate-300 uppercase tracking-wider">
              #
            </th>
            <th className="px-6 py-4 text-left text-xs font-semibold text-slate-300 uppercase tracking-wider">
              Atomic Claim
            </th>
            <th className="px-6 py-4 text-left text-xs font-semibold text-slate-300 uppercase tracking-wider">
              Status
            </th>
            <th className="px-6 py-4 text-left text-xs font-semibold text-slate-300 uppercase tracking-wider">
              Confidence
            </th>
            <th className="px-6 py-4 text-left text-xs font-semibold text-slate-300 uppercase tracking-wider">
              Details
            </th>
          </tr>
        </thead>
        <tbody className="divide-y divide-white/5">
          {claims.map((claim, idx) => (
            <tr key={idx} className="hover:bg-white/5 transition-colors">
              <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-slate-400">
                {idx + 1}
              </td>
              <td className="px-6 py-4 text-sm text-slate-200 max-w-md font-light">
                {claim.claim}
              </td>
              <td className="px-6 py-4 whitespace-nowrap">
                <span className={`inline-flex items-center px-3 py-1 rounded-full text-xs font-bold leading-5 ${getStatusColor(claim.status)}`}>
                  <span className="mr-1.5 opacity-75">{getStatusIcon(claim.status)}</span>
                  {claim.status}
                </span>
              </td>
              <td className="px-6 py-4 whitespace-nowrap">
                <div className="flex items-center">
                  <div className="w-24 bg-white/10 rounded-full h-1.5 mr-3">
                    <div
                      className={`h-1.5 rounded-full shadow-lg ${claim.confidence >= 0.75
                          ? 'bg-green-400'
                          : claim.confidence >= 0.5
                            ? 'bg-yellow-400'
                            : 'bg-red-400'
                        }`}
                      style={{ width: `${claim.confidence * 100}%` }}
                    ></div>
                  </div>
                  <span className="text-sm font-medium text-slate-300">{(claim.confidence * 100).toFixed(0)}%</span>
                </div>
              </td>
              <td className="px-6 py-4 whitespace-nowrap text-sm">
                <button
                  onClick={() => setExpandedClaim(expandedClaim === idx ? null : idx)}
                  className="text-blue-300 hover:text-white font-medium transition-colors"
                >
                  {expandedClaim === idx ? 'Close' : 'View'}
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default VerificationTable;
