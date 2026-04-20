import { useState } from 'react';
import { api } from '../api';
import { Radar, Users2, Mail, Activity, ArrowRight, Loader2, CheckCircle2, Zap, Shield, Clock, XCircle, AlertTriangle } from 'lucide-react';

const steps = [
  { id: 'signal', label: 'Scan fintech signals', icon: Radar, sub: 'Inc42 + Entrackr + Google News · Claude scores intent' },
  { id: 'enrich', label: 'Enrich DMU', icon: Users2, sub: 'Google Search scrape via Apify · 4 roles extracted' },
  { id: 'draft', label: 'Draft + firewall', icon: Mail, sub: 'Role-specific Claude drafts · compliance sub-workflow audits each' },
  { id: 'activate', label: 'Activation follow-up', icon: Activity, sub: '7-day integration SLA · AM action plan + CTO nudge' },
];

function StepBadge({ state }) {
  if (state === 'done') return <span className="inline-flex items-center gap-1 text-accent text-xs"><CheckCircle2 size={12} /> done</span>;
  if (state === 'running') return <span className="inline-flex items-center gap-1 text-warn text-xs"><Loader2 size={12} className="animate-spin" /> running…</span>;
  if (state === 'error') return <span className="text-danger text-xs">error</span>;
  return <span className="text-muted text-xs">pending</span>;
}

export default function UnifiedFlow({ onJumpToDmu, onJumpToOutreach, sharedDmu, setSharedDmu, sharedOutreach, setSharedOutreach, sharedActivation, setSharedActivation }) {
  const [state, setState] = useState({ signal: 'pending', enrich: 'pending', draft: 'pending', activate: 'pending' });
  const [pickedLead, setPickedLead] = useState(null);
  const [contacts, setContacts] = useState(null);
  const [outreach, setOutreach] = useState(sharedOutreach || null);
  const [activation, setActivation] = useState(sharedActivation || null);
  const [error, setError] = useState(null);
  const [running, setRunning] = useState(false);

  async function runFlow() {
    setRunning(true);
    setError(null);
    setState({ signal: 'running', enrich: 'pending', draft: 'pending', activate: 'pending' });
    setPickedLead(null); setContacts(null); setOutreach(null); setActivation(null);

    try {
      const sig = await api.scanSignals();
      const leads = (sig.leads || []).filter((l) => l.companyName && l.intentScore >= 30);
      if (!leads.length) throw new Error('No leads scored above intent threshold. Try again in a few minutes.');
      const top = leads[0];
      setPickedLead(top);
      setState((s) => ({ ...s, signal: 'done', enrich: 'running' }));

      const dmu = await api.enrichDmu(top.companyName, '');
      const dmuData = dmu.dmu || dmu;
      const foundContacts = dmuData.contacts || [];
      setContacts(foundContacts);
      setSharedDmu?.(dmuData);
      if (!foundContacts.length) {
        setState((s) => ({ ...s, enrich: 'done', draft: 'pending', activate: 'pending' }));
        setError('DMU scrape returned 0 contacts — LinkedIn snippets may not be public for this company. Try another.');
        setRunning(false);
        return;
      }
      setState((s) => ({ ...s, enrich: 'done', draft: 'running' }));

      const out = await api.generateOutreach(top, foundContacts);
      const outData = out.outreach || out;
      setOutreach(outData);
      setSharedOutreach?.(outData);
      setState((s) => ({ ...s, draft: 'done', activate: 'running' }));

      const act = await api.advanceActivation({
        leadId: top.leadId,
        companyName: top.companyName,
        signedAt: new Date(Date.now() - 4 * 86400000).toISOString(),
        blostemProductFit: top.blostemProductFit,
        partnerCto: foundContacts.find((c) => c.dmuRole === 'CTO_ENG')?.name || 'Partner CTO',
        blostemAm: 'Blostem AM',
        milestones: [
          { id: 'sdk_install', label: 'SDK installed in sandbox', order: 1, expectedDayOffset: 1, status: 'done' },
          { id: 'sandbox_call', label: 'First sandbox API call', order: 2, expectedDayOffset: 2, status: 'done' },
          { id: 'test_fd', label: 'First test FD/RD booked in sandbox', order: 3, expectedDayOffset: 4, status: 'in_progress', notes: 'Waiting on bank KYC doc format' },
          { id: 'production', label: 'First production FD/RD by real customer', order: 4, expectedDayOffset: 7, status: 'pending' },
        ],
      });
      const actData = act.activation || act;
      setActivation(actData);
      setSharedActivation?.(actData);
      setState((s) => ({ ...s, activate: 'done' }));
    } catch (e) {
      setError(e.message);
      setState((s) => ({
        signal: s.signal === 'running' ? 'error' : s.signal,
        enrich: s.enrich === 'running' ? 'error' : s.enrich,
        draft: s.draft === 'running' ? 'error' : s.draft,
        activate: s.activate === 'running' ? 'error' : s.activate,
      }));
    } finally {
      setRunning(false);
    }
  }

  return (
    <div className="space-y-6">
      <div className="p-6 bg-gradient-to-br from-neutral-50 to-white border border-edge rounded-xl">
        <div className="flex items-start justify-between gap-4 flex-wrap">
          <div>
            <h1 className="text-2xl font-semibold text-ink flex items-center gap-2">
              <Zap size={22} className="text-accent" /> Signal → Signed → Live in 7 days
            </h1>
            <p className="text-sm text-muted mt-2 max-w-2xl">
              Watch the full Blostem revenue engine run end-to-end: a fresh fintech signal from public news → real LinkedIn scraping to find the 4 decision-makers → role-specific Claude drafts run through a compliance firewall → post-signing 7-day activation coaching. Every step is a live n8n workflow.
            </p>
          </div>
          <button
            onClick={runFlow}
            disabled={running}
            className="px-5 py-3 bg-accent text-white font-semibold rounded-md hover:brightness-110 disabled:opacity-50 flex items-center gap-2 shrink-0"
          >
            {running ? <Loader2 size={18} className="animate-spin" /> : <Zap size={18} />}
            {running ? 'Running pipeline…' : 'Run full pipeline'}
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-3">
        {steps.map((s, i) => {
          const Icon = s.icon;
          const st = state[s.id];
          const done = st === 'done';
          return (
            <div key={s.id} className={`p-4 bg-panel border rounded-lg transition ${done ? 'border-accent/40' : st === 'running' ? 'border-warn/40' : 'border-edge'}`}>
              <div className="flex items-center justify-between mb-2">
                <Icon size={18} className={done ? 'text-accent' : st === 'running' ? 'text-warn' : 'text-muted'} />
                <StepBadge state={st} />
              </div>
              <div className="text-sm text-ink font-medium">{i + 1}. {s.label}</div>
              <div className="text-xs text-muted mt-1 leading-snug">{s.sub}</div>
            </div>
          );
        })}
      </div>

      {error && <div className="p-3 rounded-md bg-danger/10 border border-danger/40 text-danger text-sm">{error}</div>}

      {pickedLead && (
        <div className="p-5 bg-panel border border-edge rounded-lg">
          <div className="flex items-center gap-2 text-xs text-muted uppercase mb-2"><Radar size={12} /> Signal picked</div>
          <div className="flex items-center gap-3 flex-wrap">
            <div className="text-ink font-semibold text-lg">{pickedLead.companyName}</div>
            <span className="px-2 py-0.5 rounded bg-edge text-xs">{pickedLead.signalType?.replace(/_/g, ' ')}</span>
            <span className="text-xs text-accent font-mono">intent {pickedLead.intentScore}</span>
            <span className="text-xs text-muted">fit: {pickedLead.blostemProductFit}</span>
          </div>
          <p className="text-sm text-muted mt-2">{pickedLead.reasoning}</p>
        </div>
      )}

      {contacts && contacts.length > 0 && (
        <div className="p-5 bg-panel border border-edge rounded-lg">
          <div className="flex items-center justify-between mb-3">
            <div className="flex items-center gap-2 text-xs text-muted uppercase"><Users2 size={12} /> DMU found via Google Search scraping</div>
            <button onClick={() => onJumpToDmu(pickedLead)} className="text-xs text-accent hover:text-ink flex items-center gap-1">
              Open full DMU panel <ArrowRight size={12} />
            </button>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
            {contacts.map((c, i) => (
              <div key={i} className="text-sm text-ink">
                <span className="text-accent text-xs mr-2">{c.dmuRole}</span>
                <span className="font-medium">{c.name}</span>
                <span className="text-muted"> · {c.title}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {outreach && (
        <div className="p-5 bg-panel border border-edge rounded-lg">
          <div className="flex items-center justify-between mb-3">
            <div className="flex items-center gap-2 text-xs text-muted uppercase"><Shield size={12} /> {outreach.messageCount} drafts · firewall verdict</div>
            <button onClick={() => onJumpToOutreach(pickedLead, contacts)} className="text-xs text-accent hover:text-ink flex items-center gap-1">
              Open full outreach panel <ArrowRight size={12} />
            </button>
          </div>
          <div className={`inline-flex items-center gap-2 text-sm font-medium ${outreach.allPassed ? 'text-accent' : 'text-warn'}`}>
            {outreach.allPassed ? <CheckCircle2 size={14} /> : <Shield size={14} />}
            {outreach.allPassed ? 'All drafts cleared on first attempt' : 'Firewall rewrote at least one draft'}
          </div>
          <div className="mt-3 grid grid-cols-1 md:grid-cols-2 gap-3">
            {(outreach.messages || []).slice(0, 2).map((m, i) => {
              const c = contacts?.[i] || {};
              const body = m.finalMessage || m.rewrite || '';
              return (
                <div key={i} className="p-3 bg-neutral-100 rounded border border-edge">
                  <div className="text-xs text-muted">{m.dmuRole || c.dmuRole} · {m.channel || 'email'}</div>
                  <div className="text-sm text-ink mt-1 line-clamp-4 whitespace-pre-wrap">{body}</div>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {activation && (() => {
        const health = activation.overallHealth || 'on_track';
        const healthStyle =
          health === 'on_track' ? 'bg-accent/10 text-accent border-accent/40' :
          health === 'at_risk'  ? 'bg-warn/15 text-warn border-warn/40' :
                                  'bg-danger/10 text-danger border-danger/40';
        const HealthIcon = health === 'on_track' ? CheckCircle2 : health === 'at_risk' ? AlertTriangle : XCircle;
        const milestones = activation.milestones || [];
        const day = activation.daysElapsed ?? 0;
        const stuck = activation.stuckMilestones?.[0];
        return (
          <div className="p-5 bg-panel border border-edge rounded-lg space-y-4">
            <div className="flex items-center gap-3 flex-wrap">
              <div className="flex items-center gap-2 text-xs text-muted uppercase tracking-wide">
                <Activity size={12} /> Sales enablement · post-signing activation
              </div>
              <span className="text-xs text-muted font-mono">Day {day} of 7 · Blostem integration SLA</span>
              <span className={`ml-auto inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md border text-xs font-medium ${healthStyle}`}>
                <HealthIcon size={12} /> {health.replace(/_/g, ' ')} · risk {activation.riskScore ?? 0}/100
              </span>
            </div>

            <div className="text-ink font-medium">{activation.headline}</div>

            {milestones.length > 0 && (
              <div className="flex items-center gap-0">
                {milestones.map((m, i) => {
                  const done = m.status === 'done';
                  const progress = m.status === 'in_progress';
                  const blocked = m.status === 'blocked';
                  const dotColor =
                    done ? 'bg-accent text-white border-accent' :
                    progress ? 'bg-warn text-white border-warn' :
                    blocked ? 'bg-danger text-white border-danger' :
                    'bg-white text-muted border-edge';
                  const Icon = done ? CheckCircle2 : progress ? Clock : blocked ? XCircle : null;
                  return (
                    <div key={m.id} className="flex-1 flex flex-col items-center relative">
                      <div className={`w-8 h-8 rounded-full border-2 flex items-center justify-center z-10 ${dotColor}`}>
                        {Icon ? <Icon size={14} /> : <div className="w-2 h-2 rounded-full bg-current opacity-40" />}
                      </div>
                      <div className="text-[10px] text-muted font-mono mt-2">Day {m.expectedDayOffset}</div>
                      <div className="text-xs text-ink text-center mt-1 leading-tight max-w-[140px]">{m.label}</div>
                      {i < milestones.length - 1 && (
                        <div className={`absolute top-4 left-1/2 w-full h-0.5 ${done ? 'bg-accent' : 'bg-edge'}`} style={{ zIndex: 0 }} />
                      )}
                    </div>
                  );
                })}
              </div>
            )}

            {stuck && (
              <div className="p-3 bg-warn/5 border border-warn/30 rounded">
                <div className="text-xs text-warn uppercase tracking-wide font-medium">Stuck · {stuck.label}</div>
                <div className="text-sm text-ink mt-1.5">Blocker: {stuck.blocker}</div>
                <div className="text-sm text-accent mt-1">→ Suggested unblock: {stuck.suggestedUnblock}</div>
              </div>
            )}

            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              <div className="p-3 border border-edge rounded bg-neutral-50">
                <div className="text-xs text-muted uppercase tracking-wide mb-1.5">Blostem AM · next 24h action</div>
                <div className="text-sm text-ink leading-relaxed">{activation.blostemAmAction}</div>
              </div>
              <div className="p-3 border border-accent/30 rounded bg-accent/5">
                <div className="text-xs text-accent uppercase tracking-wide mb-1.5 font-medium">Pre-drafted nudge → partner CTO</div>
                <div className="text-sm text-ink leading-relaxed whitespace-pre-wrap">{activation.partnerCtoNudge}</div>
              </div>
            </div>
          </div>
        );
      })()}
    </div>
  );
}
