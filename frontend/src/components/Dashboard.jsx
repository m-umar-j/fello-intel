import React, { useState, useRef, useEffect } from 'react';
import { Terminal, Building2, Target, Zap, Play, FileText, Share2, Globe, CheckCircle, Users, Cpu, Info } from 'lucide-react';

// --- GLOBAL URL CONFIG ---
// Automatically switches between local and production backend
const API_BASE = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1'
  ? 'http://localhost:8000'
  : '';

export default function FelloDashboard() {
  const [ipValue, setIpValue] = useState('64.233.160.0');
  const [domainValue, setDomainValue] = useState('google.com');
  const [activityValue, setActivityValue] = useState('/enterprise-docs, /pricing, /contact-us, time=10 min');
  
  const [logs, setLogs] = useState([]);
  const [result, setResult] = useState(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [isSyncing, setIsSyncing] = useState(false);
  const logsEndRef = useRef(null);

  useEffect(() => {
    logsEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [logs]);

  // --- CORE LOGIC: RUN AGENT ---
  const handleAnalyze = async () => {
    setIsProcessing(true);
    setLogs(['[SYSTEM] Initiating Intelligence Protocol...']);
    setResult(null);

    try {
      const response = await fetch(`${API_BASE}/analyze-stream`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
          "input_data": ipValue,
          "activity_signals": activityValue,
          "domain": domainValue 
        })
      });

      const reader = response.body.getReader();
      const decoder = new TextDecoder();

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        const chunk = decoder.decode(value);
        const lines = chunk.split('\n\n');
        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const data = JSON.parse(line.replace('data: ', ''));
            if (data.message === 'COMPLETE') {
              setResult(data.result);
              setLogs(prev => [...prev, '[SUCCESS] Analysis complete.']);
            } else {
              setLogs(prev => [...prev, `> ${data.message}`]);
            }
          }
        }
      }
    } catch (error) {
      setLogs(prev => [...prev, `[ERROR] ${error.message}`]);
    } finally { setIsProcessing(false); }
  };

  const handleDownloadPDF = async () => {
    if (!result) return;
    try {
      const res = await fetch(`${API_BASE}/generate-report`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(result)
      });
      const blob = await res.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `Fello_Report_${result.company_name || 'Account'}.pdf`;
      document.body.appendChild(a);
      a.click();
      a.remove();
    } catch (err) { alert("PDF generation failed."); }
  };

  const handleSyncSheets = async () => {
    if (!result) return;
    setIsSyncing(true);
    try {
      await fetch(`${API_BASE}/sync-sheets`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(result)
      });
      setLogs(prev => [...prev, '[SYSTEM] Data successfully synced to Google Sheets.']);
    } catch (err) { setLogs(prev => [...prev, '[ERROR] Sheets sync failed.']); } 
    finally { setIsSyncing(false); }
  };

  return (
    <div className="min-h-screen bg-zinc-50 text-zinc-900">
      <nav className="bg-white border-b border-zinc-200 px-8 py-4 flex justify-between items-center sticky top-0 z-10">
        <div className="flex items-center gap-2">
          <Zap className="w-6 h-6 text-blue-600 fill-current" />
          <span className="font-bold text-xl tracking-tight uppercase">Fello IQ</span>
        </div>
        <div className="text-xs font-bold px-3 py-1 bg-zinc-100 rounded-full border border-zinc-200">
          MODE: <span className="text-blue-600 font-black">ENRICHMENT</span>
        </div>
      </nav>

      <main className="max-w-7xl mx-auto p-8 grid grid-cols-1 lg:grid-cols-12 gap-8">
        {/* INPUTS & LOGS */}
        <div className="lg:col-span-4 space-y-6">
          <div className="bg-white border border-zinc-200 rounded-2xl p-6 shadow-sm">
            <h2 className="text-[10px] font-black uppercase tracking-[0.2em] text-zinc-400 mb-6">Signals</h2>
            <div className="space-y-4">
              <div>
                <label className="text-[10px] font-bold text-zinc-500 uppercase block mb-1">IP Address</label>
                <input className="w-full bg-zinc-50 border border-zinc-200 rounded-lg p-3 text-sm outline-none focus:ring-2 ring-blue-500/10" value={ipValue} onChange={(e) => setIpValue(e.target.value)} />
              </div>
              <div>
                <label className="text-[10px] font-bold text-zinc-500 uppercase block mb-1">Domain</label>
                <input className="w-full bg-zinc-50 border border-zinc-200 rounded-lg p-3 text-sm outline-none focus:ring-2 ring-blue-500/10" value={domainValue} onChange={(e) => setDomainValue(e.target.value)} />
              </div>
              <div>
                <label className="text-[10px] font-bold text-zinc-500 uppercase block mb-1">Activity</label>
                <textarea className="w-full bg-zinc-50 border border-zinc-200 rounded-lg p-3 text-sm h-24 outline-none focus:ring-2 ring-blue-500/10" value={activityValue} onChange={(e) => setActivityValue(e.target.value)} />
              </div>
              <button onClick={handleAnalyze} disabled={isProcessing} className="w-full bg-black text-white font-bold py-3.5 rounded-xl hover:opacity-90 transition-all flex items-center justify-center gap-2 disabled:opacity-50">
                <Play className="w-4 h-4 fill-current" /> {isProcessing ? "Researching..." : "Launch Crew"}
              </button>
            </div>
          </div>

          <div className="bg-zinc-900 rounded-2xl p-4 shadow-xl overflow-hidden">
            <div className="flex items-center gap-2 mb-3 border-b border-zinc-800 pb-2">
              <Terminal className="w-3 h-3 text-zinc-500" />
              <span className="text-[9px] font-mono text-zinc-500 uppercase tracking-widest">Process Stream</span>
            </div>
            <div className="font-mono text-[10px] h-40 overflow-y-auto text-zinc-400 custom-scrollbar">
              {logs.map((log, i) => <div key={i} className={log.includes('[SUCCESS]') ? 'text-blue-400 font-bold' : ''}>_ {log}</div>)}
              <div ref={logsEndRef} />
            </div>
          </div>
        </div>

        {/* RESULTS AREA */}
        <div className="lg:col-span-8">
          {result ? (
            <div className="space-y-6 animate-in fade-in slide-in-from-bottom-2 duration-500">
              <div className="grid grid-cols-3 gap-4">
                <div className="bg-white border border-zinc-200 p-6 rounded-2xl shadow-sm text-center">
                  <div className="text-[10px] font-bold text-zinc-400 uppercase mb-1">Intent</div>
                  <div className="text-3xl font-black">{result.intent_score}<span className="text-sm text-blue-600">/10</span></div>
                </div>
                <div className="bg-white border border-zinc-200 p-6 rounded-2xl shadow-sm text-center">
                  <div className="text-[10px] font-bold text-zinc-400 uppercase mb-1">Stage</div>
                  <div className="text-lg font-bold text-blue-600">{result.intent_stage}</div>
                </div>
                <div className="bg-white border border-zinc-200 p-6 rounded-2xl shadow-sm text-center">
                  <div className="text-[10px] font-bold text-zinc-400 uppercase mb-1">Revenue</div>
                  <div className="text-lg font-bold">{result.annual_revenue}</div>
                </div>
              </div>

              <div className="bg-white border border-zinc-200 rounded-3xl p-8 shadow-sm">
                <h3 className="text-xl font-black mb-6 flex items-center gap-3">
                   <div className="w-2 h-8 bg-blue-600 rounded-full" /> {result.company_name}
                </h3>
                
                <p className="text-zinc-600 leading-relaxed text-sm mb-4 italic">"{result.ai_summary}"</p>
                
                {/* LIKELY PERSONA BADGE ADDED HERE */}
                {result.likely_persona && (
                  <div className="mb-8 inline-flex items-center gap-2 px-3 py-1.5 bg-blue-50 text-blue-700 rounded-lg text-xs font-bold border border-blue-100">
                    <Target className="w-3.5 h-3.5" /> Target Persona: {result.likely_persona}
                  </div>
                )}
                
                <div className="grid grid-cols-2 gap-12">
                  <div className="space-y-8">
                    <div>
                      <h4 className="text-[10px] font-black uppercase text-zinc-400 tracking-widest mb-4 flex items-center gap-2"><Target className="w-3 h-3"/> Sales Actions</h4>
                      <ul className="space-y-3">
                        {result.recommended_sales_actions?.map((a, i) => (
                          <li key={i} className="text-xs flex items-start gap-2 font-medium">
                            <CheckCircle className="w-4 h-4 text-blue-600 shrink-0 mt-0.5" /> {a}
                          </li>
                        ))}
                      </ul>
                    </div>
                    <div>
                      <h4 className="text-[10px] font-black uppercase text-zinc-400 tracking-widest mb-4 flex items-center gap-2"><Cpu className="w-3 h-3"/> Tech Stack</h4>
                      <div className="flex flex-wrap gap-2">
                        {result.tech_stack?.map((t, i) => (
                          <span key={i} className="px-2 py-1 bg-zinc-100 border border-zinc-200 rounded text-[9px] font-bold text-zinc-600 italic">#{t}</span>
                        ))}
                      </div>
                    </div>
                  </div>

                  <div className="space-y-8">
                    <div>
                      <h4 className="text-[10px] font-black uppercase text-zinc-400 tracking-widest mb-4">Firmographics</h4>
                      <div className="space-y-2 text-xs">
                        <div className="flex justify-between"><span className="text-zinc-400">HQ</span> <span className="font-bold">{result.headquarters}</span></div>
                        <div className="flex justify-between"><span className="text-zinc-400">Industry</span> <span className="font-bold">{result.industry}</span></div>
                        <div className="flex justify-between"><span className="text-zinc-400">Size</span> <span className="font-bold">{result.company_size} emp</span></div>
                      </div>
                    </div>
                    <div>
                      <h4 className="text-[10px] font-black uppercase text-zinc-400 tracking-widest mb-3 flex items-center gap-2"><Users className="w-3 h-3"/> Leadership</h4>
                      <div className="space-y-1.5 mb-2">
                        {result.leadership_team?.map((member, i) => (
                          <div key={i} className="text-[11px] font-medium text-zinc-700 bg-zinc-50 px-2 py-1 rounded border border-zinc-100">{member}</div>
                        ))}
                      </div>
                      <div className="flex items-center gap-1.5 text-[9px] text-zinc-400 italic">
                        <Info className="w-3 h-3" /> Note: Leadership data is mock (Tier restricted API)
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              <div className="flex gap-4">
                <button onClick={handleDownloadPDF} className="flex-1 bg-white border border-zinc-200 py-4 rounded-2xl font-black text-xs uppercase tracking-widest flex items-center justify-center gap-2 hover:bg-zinc-50 shadow-sm transition-all active:scale-95">
                  <FileText className="w-5 h-5 text-red-500" /> Download PDF
                </button>
                <button onClick={handleSyncSheets} disabled={isSyncing} className="flex-1 bg-white border border-zinc-200 py-4 rounded-2xl font-black text-xs uppercase tracking-widest flex items-center justify-center gap-2 hover:bg-zinc-50 shadow-sm disabled:opacity-50 transition-all active:scale-95">
                  <Share2 className="w-5 h-5 text-emerald-500" /> {isSyncing ? "Syncing..." : "Sync to Sheets"}
                </button>
                <a href="https://docs.google.com/spreadsheets/d/181US_5P5PnubcMmjR8ByPgmTuIMUjL4wSVEVMRgPz1M/" target="_blank" rel="noreferrer" className="flex-1 bg-white border border-zinc-200 py-4 rounded-2xl font-black text-xs uppercase tracking-widest flex items-center justify-center gap-2 hover:bg-zinc-50 shadow-sm transition-all active:scale-95">
                  <Globe className="w-5 h-5 text-blue-500" /> View Sheet
                </a>
              </div>
            </div>
          ) : (
            <div className="h-full min-h-[500px] border-2 border-dashed border-zinc-200 rounded-[3rem] flex flex-col items-center justify-center text-zinc-400 gap-4 opacity-40">
              <Globe className="w-16 h-16" />
              <p className="font-black text-xs uppercase tracking-[0.3em]">Awaiting Identity Signals</p>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}