import { useState, useEffect } from 'react';
import { api } from '../api';
import { Mail, Shield, ShieldCheck, ShieldAlert, Loader2, Copy, CheckCircle2, AlertTriangle } from 'lucide-react';

const channelColor = {
  email: 'bg-accent/10 text-accent border-accent/30',
  linkedin_inmail: 'bg-white/5 text-accent/80 border-edge',
  linkedin_connect: 'bg-white/5 text-muted border-edge',
};

function ComplianceBadge({ passed, violations }) {
  if (passed) {
    return (
      <span className="inline-flex items-center gap-1 px-2 py-1 rounded-md bg-accent/15 text-accent text-xs border border-accent/30">
        <ShieldCheck size={12} /> Compliance: PASSED
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1 px-2 py-1 rounded-md bg-warn/15 text-warn text-xs border border-warn/30">
      <ShieldAlert size={12} /> Rewritten by firewall ({violations?.length || 0} issue{violations?.length === 1 ? '' : 's'})
    </span>
  );
}

export default function OutreachPanel({ lead, contacts, initialResult, onResult }) {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(initialResult || null);
  const [error, setError] = useState(null);
  const [copied, setCopied] = useState(null);

  useEffect(() => {
    if (initialResult && !result) setResult(initialResult);
  }, [initialResult]);

  async function generate() {
    if (!lead || !contacts?.length) return;
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const res = await api.generateOutreach(lead, contacts);
      const payload = res.outreach || res;
      setResult(payload);
      onResult?.(payload);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  const copy = (text, idx) => {
    navigator.clipboard.writeText(text);
    setCopied(idx);
    setTimeout(() => setCopied(null), 1500);
  };

  if (!lead || !contacts?.length) {
    return (
      <div className="text-center py-16 border border-dashed border-edge rounded-lg">
        <Mail size={28} className="mx-auto text-muted mb-2" />
        <div className="text-sm text-muted">Pick a lead from <span className="text-accent">Pipeline Intelligence</span>, then enrich the DMU to unlock outreach generation.</div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-start justify-between gap-4">
        <div>
          <h1 className="text-xl font-semibold text-ink flex items-center gap-2">
            <Mail size={20} className="text-accent" /> Outreach + Compliance Firewall
          </h1>
          <p className="text-sm text-muted mt-1">
            Role-specific drafts via Claude. Each message passes through an RBI/DPDP/SEBI compliance firewall (sub-workflow) that blocks guaranteed-return language, dark patterns, DPDP violations, and misleading TSP claims before you see it.
          </p>
        </div>
        <button
          onClick={generate}
          disabled={loading}
          className="px-4 py-2 bg-accent text-white font-medium rounded-md hover:brightness-110 disabled:opacity-50 flex items-center gap-2 shrink-0"
        >
          {loading ? <Loader2 size={16} className="animate-spin" /> : <Shield size={16} />}
          {loading ? `Drafting + auditing ${contacts.length}…` : `Generate & audit ${contacts.length} message${contacts.length === 1 ? '' : 's'}`}
        </button>
      </div>

      <div className="p-3 bg-panel border border-edge rounded-lg text-sm flex items-center gap-3 flex-wrap">
        <span className="text-muted">Lead:</span>
        <span className="text-ink font-medium">{lead.companyName}</span>
        {lead.blostemProductFit && <span className="px-2 py-0.5 rounded bg-edge text-xs">{lead.blostemProductFit}</span>}
        {lead.intentScore && <span className="text-xs text-accent font-mono">intent {lead.intentScore}</span>}
        <span className="text-muted ml-auto">{contacts.length} DMU contacts</span>
      </div>

      {error && <div className="p-3 rounded-md bg-danger/10 border border-danger/40 text-danger text-sm">{error}</div>}

      {result && (
        <>
          <div className="p-4 bg-panel border border-edge rounded-lg">
            <div className="flex items-center gap-3 text-sm">
              {result.allPassed ? (
                <CheckCircle2 size={18} className="text-accent" />
              ) : (
                <AlertTriangle size={18} className="text-warn" />
              )}
              <div className="text-ink font-medium">
                {result.allPassed
                  ? 'All drafts passed the compliance firewall on first shot.'
                  : 'Firewall rewrote one or more drafts. Review the diffs below.'}
              </div>
              <div className="ml-auto text-xs text-muted font-mono">
                generated {new Date(result.generatedAt).toLocaleTimeString()}
              </div>
            </div>
          </div>

          <div className="space-y-4">
            {(result.messages || []).map((m, i) => {
              const c = contacts?.[i] || {};
              const role = m.dmuRole || c.dmuRole || '—';
              const name = m.name || c.name || '';
              const title = m.title || c.title || '';
              const channel = m.channel || 'email';
              const body = m.finalMessage || m.rewrite || '';
              return (
              <div key={i} className="p-5 bg-panel border border-edge rounded-lg">
                <div className="flex items-start justify-between gap-3 flex-wrap">
                  <div>
                    <div className="text-xs text-muted uppercase tracking-wide">{role}</div>
                    <div className="text-ink font-semibold mt-0.5">{name} {title && <span className="text-muted font-normal">· {title}</span>}</div>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className={`text-xs px-2 py-1 rounded-md border ${channelColor[channel] || 'bg-edge text-muted border-edge'}`}>
                      {channel.replace(/_/g, ' ')}
                    </span>
                    <ComplianceBadge passed={m.compliancePassed} violations={m.violations} />
                  </div>
                </div>

                {m.subject && (
                  <div className="mt-4 text-sm">
                    <span className="text-xs text-muted uppercase">Subject</span>
                    <div className="text-ink font-medium mt-0.5">{m.subject}</div>
                  </div>
                )}

                <div className="mt-3 p-4 bg-neutral-100 rounded border border-edge text-sm whitespace-pre-wrap text-ink">
                  {body}
                </div>

                <div className="flex items-center justify-between mt-3">
                  <div className="text-xs text-muted">
                    {m.verdictSummary}
                  </div>
                  <button
                    onClick={() => copy(body, i)}
                    className="text-xs text-accent hover:text-ink flex items-center gap-1"
                  >
                    <Copy size={12} /> {copied === i ? 'Copied' : 'Copy'}
                  </button>
                </div>

                {!m.compliancePassed && m.violations?.length > 0 && (
                  <details className="mt-3">
                    <summary className="text-xs text-warn cursor-pointer hover:text-ink">
                      Show firewall diff ({m.violations.length} violation{m.violations.length === 1 ? '' : 's'})
                    </summary>
                    <div className="mt-2 space-y-2">
                      {m.violations.map((v, vi) => (
                        <div key={vi} className="p-3 bg-warn/5 border border-warn/30 rounded text-xs">
                          <div className="font-semibold text-warn">{v.rule} · {v.severity}</div>
                          <div className="text-muted mt-1">{v.explanation}</div>
                          {v.quote && <div className="text-muted mt-1 italic">&ldquo;{v.quote}&rdquo;</div>}
                        </div>
                      ))}
                      {m.originalDraft && (
                        <div className="p-3 bg-danger/5 border border-danger/30 rounded text-xs">
                          <div className="font-semibold text-danger mb-1">Original draft (blocked):</div>
                          <div className="text-muted whitespace-pre-wrap">{m.originalDraft}</div>
                        </div>
                      )}
                    </div>
                  </details>
                )}
              </div>
              );
            })}
          </div>
        </>
      )}
    </div>
  );
}
