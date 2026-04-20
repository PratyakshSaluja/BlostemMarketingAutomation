import { useState } from 'react';
import { api } from '../api';
import { Radar, ArrowRight, TrendingUp, ExternalLink, Loader2 } from 'lucide-react';

const scoreColor = (s) => (s >= 75 ? 'text-accent' : s >= 50 ? 'text-warn' : 'text-muted');

export default function PipelinePanel({ onPickLead }) {
  const [loading, setLoading] = useState(false);
  const [leads, setLeads] = useState([]);
  const [error, setError] = useState(null);
  const [lastRun, setLastRun] = useState(null);

  async function scan() {
    setLoading(true);
    setError(null);
    try {
      const res = await api.scanSignals();
      const list = res.leads || res || [];
      setLeads(Array.isArray(list) ? list : []);
      setLastRun(new Date());
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-semibold text-ink flex items-center gap-2">
            <Radar size={20} className="text-accent" /> Pipeline Intelligence
          </h1>
          <p className="text-sm text-muted mt-1">Scans Inc42, Entrackr & Google News India fintech RSS. Claude scores each signal 0–100 on Blostem buying intent.</p>
        </div>
        <button
          onClick={scan}
          disabled={loading}
          className="px-4 py-2 bg-accent text-white font-medium rounded-md hover:brightness-110 disabled:opacity-50 flex items-center gap-2"
        >
          {loading ? <Loader2 size={16} className="animate-spin" /> : <Radar size={16} />}
          {loading ? 'Scanning live feeds…' : 'Scan Signals Now'}
        </button>
      </div>

      {error && <div className="p-3 rounded-md bg-danger/10 border border-danger/40 text-danger text-sm">{error}</div>}

      {lastRun && (
        <div className="text-xs text-muted font-mono">Last scan: {lastRun.toLocaleString()} · {leads.length} ranked leads</div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {leads.map((l) => (
          <div key={l.leadId} className="p-5 bg-panel border border-edge rounded-lg hover:border-accent/40 transition">
            <div className="flex items-start justify-between gap-3">
              <div>
                <div className="text-ink font-semibold">{l.companyName}</div>
                <div className="text-xs text-muted mt-0.5 uppercase tracking-wide">{l.signalType?.replace(/_/g, ' ')} · {l.blostemProductFit}</div>
              </div>
              <div className={`text-2xl font-mono font-bold ${scoreColor(l.intentScore)}`}>{l.intentScore}</div>
            </div>
            <p className="text-sm text-muted mt-3">{l.reasoning}</p>
            <div className="mt-3 p-3 bg-neutral-100 rounded border border-edge text-sm italic text-ink">
              <span className="text-xs text-muted uppercase block mb-1">Suggested hook</span>
              “{l.suggestedHook}”
            </div>
            <div className="flex items-center justify-between mt-4 pt-3 border-t border-edge">
              <a href={l.sourceUrl} target="_blank" rel="noreferrer" className="text-xs text-muted hover:text-accent flex items-center gap-1 truncate max-w-[60%]">
                <ExternalLink size={12} /> {l.sourceName} · {l.sourceTitle?.slice(0, 60)}
              </a>
              <button
                onClick={() => onPickLead(l)}
                className="text-xs text-accent hover:text-ink flex items-center gap-1 font-medium"
              >
                Enrich DMU <ArrowRight size={12} />
              </button>
            </div>
          </div>
        ))}
      </div>

      {!loading && leads.length === 0 && !error && (
        <div className="text-center py-12 border border-dashed border-edge rounded-lg">
          <TrendingUp size={28} className="mx-auto text-muted mb-2" />
          <div className="text-sm text-muted">Click <span className="text-accent">Scan Signals Now</span> to pull the latest Indian fintech news and score each for Blostem buying intent.</div>
        </div>
      )}
    </div>
  );
}
