import React from 'react';

function Header() {
  return (
    <header className="bg-slate-900/50 backdrop-blur-md border-b border-white/10 sticky top-0 z-50 transition-all duration-300">
      <div className="container mx-auto px-4 py-4 max-w-7xl">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="w-10 h-10 bg-gradient-to-br from-blue-500 to-purple-600 rounded-lg flex items-center justify-center shadow-lg shadow-purple-500/20">
              <span className="text-white font-bold text-xl">HV</span>
            </div>
            <div>
              <h1 className="text-xl font-bold text-white tracking-wide">Hallucination Verifier</h1>
              <p className="text-xs text-slate-400 font-medium">PS-03</p>
            </div>
          </div>
          <div className="text-sm text-slate-400 font-light hidden md:block">
            Powered by <span className="text-blue-400 font-medium">Local Llama (Ollama)</span> & <span className="text-purple-400 font-medium">Local Embeddings</span>
          </div>
        </div>
      </div>
    </header>
  );
}

export default Header;
