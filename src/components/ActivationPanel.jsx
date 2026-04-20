import { useState, useEffect } from 'react';
import { api } from '../api';
import { Activity, Loader2, Copy, CheckCircle2, AlertTriangle, XCircle, Clock } from 'lucide-react';

const defaultMilestones = [
  { id: 'sdk_install', label: 'SDK installed in sandbox', order: 1, expectedDayOffset: 1, status: 'done', completedAt: '2026-04-16T10:00:00Z' },
  { id: 'sandbox_call', label: 'First sandbox API call', order: 2, expectedDayOffset: 2, status: 'done', completedAt: '2026-04-17T14:00:00Z' },
  { id: 'test_fd', label: 'First test FD/RD booked in sandbox', order: 3, expectedDayOffset: 4, status: 'in_progress', notes: 'Partner CTO blocked on bank-side KYC doc format' },
  { id: 'production', label: 'First production FD/RD by real customer', order: 4, expectedDayOffset: 7, status: 'pending' },
];

const samplePartner = {
  leadId: 'niyo-fd-apr20',
  companyName: 'Niyo',
  signedAt: '2026-04-15T00:00:00Z',
  blostemProductFit: 'FD',
  partnerCto: 'Aarav Mehta (CTO, Niyo)',
  blostemAm: 'Riya Kulkarni (Blostem AM)',
  milestones: defaultMilestones,
};

const healthBadge = {
  on_track: { bg: 'bg-accent/15 text-accent border-accent/30', icon: CheckCircle2, label: 'On track' },
  at_risk: { bg: 'bg-warn/15 text-warn border-warn/30', icon: AlertTriangle, label: 'At risk' },
  stalled: { bg: 'bg-danger/15 text-danger border-danger/30', icon: XCircle, label: 'Stalled' },
};

const statusIcon = (status) =>
  status === 'done' ? <CheckCircle2 size={14} className="text-accent" /> :
  status === 'in_progress' ? <Clock size={14} className="text-warn" /> :
  <div className="w-3 h-3 rounded-full border border-muted" />;

export default function ActivationPanel({ initialResult, onResult }) {
  const [payload, setPayload] = useState(samplePartner);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(initialResult || null);
  const [error, setError] = useState(null);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    if (initialResult && !result) setResult(initialResult);
  }, [initialResult]);

  async function analyze() {
    setLoading(true);
    setError(null);
    try {
      const res = await api.advanceActivation(payload);
      const payloadRes = res.activation || res;
      setResult(payloadRes);
      onResult?.(payloadRes);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  function updateMilestone(idx, changes) {
    setPayload((p) => ({
      ...p,
      milestones: p.milestones.map((m, i) => (i === idx ? { ...m, ...changes } : m)),
    }));
  }

  const copy = (text) => {
    navigator.clipboard.writeText(text);
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  };

  const badge = result ? healthBadge[result.overallHealth] : null;
  const BadgeIcon = badge?.icon;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-semibold text-ink flex items-center gap-2">
          <Activity size={20} className="text-accent" /> Activation Tracker
        </h1>
        <p className="text-sm text-muted mt-1">
          Post-signing sales enablement. Claude reads milestone status vs. days elapsed against Blostem's 7-day integration SLA, produces an AM action plan and a copy-pasteable nudge for the partner CTO — stripped of guaranteed-return language and false RBI claims.
        </p>
      </div>

      <div className="p-4 bg-panel border border-edge rounded-lg">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-3 mb-4">
          <div>
            <label className="text-xs text-muted uppercase block mb-1">Partner</label>
            <input
              value={payload.companyName}
              onChange={(e) => setPayload({ ...payload, companyName: e.target.value })}
              className="w-full px-3 py-2 bg-neutral-50 border border-edge rounded-md text-ink text-sm focus:outline-none focus:border-accent"
            />
          </div>
          <div>
            <label className="text-xs text-muted uppercase block mb-1">Signed at</label>
            <input
              type="date"
              value={payload.signedAt.slice(0, 10)}
              onChange={(e) => setPayload({ ...payload, signedAt: e.target.value + 'T00:00:00Z' })}
              className="w-full px-3 py-2 bg-neutral-50 border border-edge rounded-md text-ink text-sm focus:outline-none focus:border-accent"
            />
          </div>
          <div>
            <label className="text-xs text-muted uppercase block mb-1">Product</label>
            <select
              value={payload.blostemProductFit}
              onChange={(e) => setPayload({ ...payload, blostemProductFit: e.target.value })}
              className="w-full px-3 py-2 bg-neutral-50 border border-edge rounded-md text-ink text-sm focus:outline-none focus:border-accent"
            >
              <option>FD</option>
              <option>RD</option>
              <option>UPI_Credit</option>
              <option>Bonds</option>
              <option>Multi</option>
            </select>
          </div>
        </div>

        <div className="space-y-2">
          <div className="text-xs text-muted uppercase">Milestones</div>
          {payload.milestones.map((m, i) => (
            <div key={m.id} className="flex items-center gap-3 py-2 border-b border-edge/50 last:border-0">
              {statusIcon(m.status)}
              <div className="flex-1 text-sm text-ink">{m.label}</div>
              <div className="text-xs text-muted font-mono">day {m.expectedDayOffset}</div>
              <select
                value={m.status}
                onChange={(e) => updateMilestone(i, { status: e.target.value })}
                className="px-2 py-1 bg-neutral-50 border border-edge rounded text-xs text-ink focus:outline-none focus:border-accent"
              >
                <option value="done">done</option>
                <option value="in_progress">in_progress</option>
                <option value="pending">pending</option>
                <option value="blocked">blocked</option>
              </select>
            </div>
          ))}
        </div>

        <div className="mt-4 flex justify-end">
          <button
            onClick={analyze}
            disabled={loading}
            className="px-4 py-2 bg-accent text-white font-medium rounded-md hover:brightness-110 disabled:opacity-50 flex items-center gap-2"
          >
            {loading ? <Loader2 size={16} className="animate-spin" /> : <Activity size={16} />}
            {loading ? 'Analyzing…' : 'Analyze Activation'}
          </button>
        </div>
      </div>

      {error && <div className="p-3 rounded-md bg-danger/10 border border-danger/40 text-danger text-sm">{error}</div>}

      {result && (
        <div className="space-y-4">
          <div className="p-5 bg-panel border border-edge rounded-lg">
            <div className="flex items-start justify-between gap-3 flex-wrap">
              <div>
                <div className="flex items-center gap-3">
                  {badge && (
                    <span className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md border text-sm font-medium ${badge.bg}`}>
                      <BadgeIcon size={14} /> {badge.label}
                    </span>
                  )}
                  <span className="text-xs text-muted font-mono">day {result.daysElapsed} of 7 · risk {result.riskScore}/100</span>
                </div>
                <div className="text-lg text-ink font-semibold mt-3">{result.headline}</div>
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="p-5 bg-panel border border-edge rounded-lg">
              <div className="text-xs text-muted uppercase tracking-wide">Blostem AM — next 24h</div>
              <div className="text-sm text-ink mt-2">{result.blostemAmAction}</div>
            </div>
            <div className="p-5 bg-panel border border-accent/30 rounded-lg glow-accent">
              <div className="flex items-center justify-between">
                <div className="text-xs text-accent uppercase tracking-wide">Nudge for partner CTO (compliance-safe)</div>
                <button
                  onClick={() => copy(result.partnerCtoNudge)}
                  className="text-xs text-accent hover:text-ink flex items-center gap-1"
                >
                  <Copy size={12} /> {copied ? 'Copied' : 'Copy'}
                </button>
              </div>
              <div className="text-sm text-ink mt-2 whitespace-pre-wrap">{result.partnerCtoNudge}</div>
            </div>
          </div>

          {result.stuckMilestones?.length > 0 && (
            <div className="p-5 bg-panel border border-edge rounded-lg">
              <div className="text-xs text-warn uppercase tracking-wide mb-3">Stuck milestones</div>
              <div className="space-y-3">
                {result.stuckMilestones.map((s) => (
                  <div key={s.id} className="p-3 bg-warn/5 border border-warn/20 rounded">
                    <div className="text-ink font-medium text-sm">{s.label}</div>
                    <div className="text-xs text-muted mt-1">Blocker: {s.blocker}</div>
                    <div className="text-xs text-accent mt-1">→ {s.suggestedUnblock}</div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {result.talkTrack?.length > 0 && (
            <div className="p-5 bg-panel border border-edge rounded-lg">
              <div className="text-xs text-muted uppercase tracking-wide mb-3">Weekly standup talk track</div>
              <ul className="space-y-2 text-sm text-ink">
                {result.talkTrack.map((t, i) => <li key={i} className="flex gap-2"><span className="text-accent">•</span>{t}</li>)}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
