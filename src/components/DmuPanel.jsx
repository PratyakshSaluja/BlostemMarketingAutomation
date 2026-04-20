import { useState, useEffect } from 'react';
import { api } from '../api';
import { Users2, Linkedin, Loader2, ArrowRight, Search } from 'lucide-react';

const roleLabel = {
  CEO_FOUNDER: 'CEO / Founder',
  CTO_ENG: 'CTO / Head of Engineering',
  HEAD_PRODUCT: 'Head of Product',
  COMPLIANCE: 'Compliance / Risk',
};

export default function DmuPanel({ lead, initialResult, onResult, onJumpToOutreach }) {
  const [companyName, setCompanyName] = useState(lead?.companyName || initialResult?.companyName || '');
  const [domain, setDomain] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(initialResult || null);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (initialResult && !result) setResult(initialResult);
  }, [initialResult]);

  async function enrich() {
    if (!companyName.trim()) return;
    setLoading(true);
    setError(null);
    try {
      const res = await api.enrichDmu(companyName.trim(), domain.trim());
      const payload = res.dmu || res;
      setResult(payload);
      onResult?.(payload);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-semibold text-ink flex items-center gap-2">
          <Users2 size={20} className="text-accent" /> DMU Enricher
        </h1>
        <p className="text-sm text-muted mt-1">
          Real Google Search scraping (via Apify) with <code className="text-accent">site:linkedin.com/in</code> queries targeting the 4 decision-making roles. Claude extracts structured contacts.
        </p>
      </div>

      <div className="p-4 bg-panel border border-edge rounded-lg">
        <div className="grid grid-cols-1 md:grid-cols-[2fr_2fr_auto] gap-3 items-end">
          <div>
            <label className="text-xs text-muted uppercase block mb-1">Company name</label>
            <input
              value={companyName}
              onChange={(e) => setCompanyName(e.target.value)}
              placeholder="e.g. NiyoX, Slice, Jar App"
              className="w-full px-3 py-2 bg-neutral-50 border border-edge rounded-md text-ink text-sm focus:outline-none focus:border-accent"
            />
          </div>
          <div>
            <label className="text-xs text-muted uppercase block mb-1">Domain (optional)</label>
            <input
              value={domain}
              onChange={(e) => setDomain(e.target.value)}
              placeholder="e.g. niyo.me"
              className="w-full px-3 py-2 bg-neutral-50 border border-edge rounded-md text-ink text-sm focus:outline-none focus:border-accent"
            />
          </div>
          <button
            onClick={enrich}
            disabled={loading || !companyName.trim()}
            className="px-4 py-2 bg-accent text-white font-medium rounded-md hover:brightness-110 disabled:opacity-50 flex items-center gap-2"
          >
            {loading ? <Loader2 size={16} className="animate-spin" /> : <Search size={16} />}
            {loading ? 'Scraping…' : 'Find DMU'}
          </button>
        </div>
        {lead && (
          <div className="mt-3 text-xs text-muted">
            Context from pipeline: <span className="text-accent">{lead.signalType}</span> · score {lead.intentScore} · fit {lead.blostemProductFit}
          </div>
        )}
      </div>

      {error && <div className="p-3 rounded-md bg-danger/10 border border-danger/40 text-danger text-sm">{error}</div>}

      {result && (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div className="text-sm text-muted">
              Found <span className="text-ink font-semibold">{result.contacts?.length || 0}</span> decision-makers
              {result.missingRoles?.length > 0 && (
                <span className="ml-3 text-warn">Missing: {result.missingRoles.map((r) => roleLabel[r] || r).join(', ')}</span>
              )}
            </div>
            {result.contacts?.length > 0 && (
              <button
                onClick={() => onJumpToOutreach(lead || { companyName, leadId: companyName.toLowerCase().replace(/[^a-z0-9]+/g, '-') }, result.contacts)}
                className="text-sm text-accent hover:text-ink flex items-center gap-1 font-medium"
              >
                Generate outreach <ArrowRight size={14} />
              </button>
            )}
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {(result.contacts || []).map((c, i) => (
              <div key={i} className="p-4 bg-panel border border-edge rounded-lg">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <div className="text-xs text-accent uppercase tracking-wide">{roleLabel[c.dmuRole] || c.dmuRole}</div>
                    <div className="text-ink font-semibold mt-0.5">{c.name}</div>
                    <div className="text-sm text-muted">{c.title}</div>
                  </div>
                  {c.linkedinUrl && (
                    <a href={c.linkedinUrl} target="_blank" rel="noreferrer" className="text-muted hover:text-accent">
                      <Linkedin size={16} />
                    </a>
                  )}
                </div>
                {c.sourceSnippet && <p className="text-xs text-muted mt-2 line-clamp-2">{c.sourceSnippet}</p>}
                {c.confidence !== undefined && (
                  <div className="text-[10px] text-muted mt-2 font-mono">confidence: {Math.round((c.confidence || 0) * 100)}%</div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
