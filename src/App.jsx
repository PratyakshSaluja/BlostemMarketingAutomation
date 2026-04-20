import { useState } from 'react';
import PipelinePanel from './components/PipelinePanel';
import DmuPanel from './components/DmuPanel';
import OutreachPanel from './components/OutreachPanel';
import ActivationPanel from './components/ActivationPanel';
import UnifiedFlow from './components/UnifiedFlow';
import ProductOverview from './components/ProductOverview';

const tabs = [
  { id: 'product', label: 'Product' },
  { id: 'flow', label: 'Unified demo' },
  { id: 'pipeline', label: 'Pipeline' },
  { id: 'dmu', label: 'DMU' },
  { id: 'outreach', label: 'Outreach' },
  { id: 'activation', label: 'Activation' },
];

const ArrowRight = () => (
  <svg width="12" height="12" viewBox="0 0 12 12" fill="none" aria-hidden="true">
    <path d="M2.5 6H9.5M9.5 6L6.5 3M9.5 6L6.5 9" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);

export default function App() {
  const [tab, setTab] = useState('product');
  const [sharedLead, setSharedLead] = useState(null);
  const [sharedContacts, setSharedContacts] = useState(null);
  const [sharedDmu, setSharedDmu] = useState(null);
  const [sharedOutreach, setSharedOutreach] = useState(null);
  const [sharedActivation, setSharedActivation] = useState(null);

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column' }}>
      <header className="nav">
        <div className="container nav-inner">
          <button className="logo" onClick={() => setTab('product')} aria-label="Blostem home">
            <span className="logo-mark">B</span>
            <span>Blostem</span>
          </button>
          <nav className="nav-links" aria-label="Primary">
            {tabs.map((t) => (
              <button
                key={t.id}
                onClick={() => setTab(t.id)}
                className={tab === t.id ? 'active' : ''}
              >
                {t.label}
              </button>
            ))}
          </nav>
          <button className="nav-cta" onClick={() => setTab('flow')}>
            Launch demo
            <span className="arrow"><ArrowRight /></span>
          </button>
        </div>
      </header>

      <main id="top" style={{ flex: 1 }}>
        <div className={tab === 'product' ? '' : 'hidden'}>
          <ProductOverview onLaunchDemo={() => setTab('flow')} />
        </div>

        <div className={tab !== 'product' ? 'demo-scope' : 'hidden'}>
          <div className="container">
            <div className={tab === 'flow' ? '' : 'hidden'}>
              <UnifiedFlow
                onJumpToDmu={(lead) => { setSharedLead(lead); setTab('dmu'); }}
                onJumpToOutreach={(lead, contacts) => { setSharedLead(lead); setSharedContacts(contacts); setTab('outreach'); }}
                sharedDmu={sharedDmu} setSharedDmu={setSharedDmu}
                sharedOutreach={sharedOutreach} setSharedOutreach={setSharedOutreach}
                sharedActivation={sharedActivation} setSharedActivation={setSharedActivation}
              />
            </div>
            <div className={tab === 'pipeline' ? '' : 'hidden'}>
              <PipelinePanel onPickLead={(lead) => { setSharedLead(lead); setTab('dmu'); }} />
            </div>
            <div className={tab === 'dmu' ? '' : 'hidden'}>
              <DmuPanel
                lead={sharedLead}
                initialResult={sharedDmu}
                onResult={(dmu) => { setSharedDmu(dmu); setSharedContacts(dmu?.contacts || []); }}
                onJumpToOutreach={(lead, contacts) => { setSharedLead(lead); setSharedContacts(contacts); setTab('outreach'); }}
              />
            </div>
            <div className={tab === 'outreach' ? '' : 'hidden'}>
              <OutreachPanel
                lead={sharedLead}
                contacts={sharedContacts}
                initialResult={sharedOutreach}
                onResult={setSharedOutreach}
              />
            </div>
            <div className={tab === 'activation' ? '' : 'hidden'}>
              <ActivationPanel
                initialResult={sharedActivation}
                onResult={setSharedActivation}
              />
            </div>
          </div>
        </div>
      </main>

      <footer className="site-foot">
        <div className="container foot-inner">
          <div className="foot-left">
            <span className="logo" style={{ fontSize: 14 }}>
              <span className="logo-mark" style={{ width: 18, height: 18, fontSize: 11 }}>B</span>
              <b>Blostem</b>
            </span>
            <span className="sep">·</span>
            <span>Signal → Signed → Live in 7 days</span>
          </div>
          <div>
            <a href="https://github.com" target="_blank" rel="noreferrer" style={{ display: 'inline-flex', alignItems: 'center', gap: 8, color: 'var(--fg)' }}>
              <svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true">
                <path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0 0 16 8c0-4.42-3.58-8-8-8z" />
              </svg>
              GitHub
            </a>
          </div>
        </div>
      </footer>
    </div>
  );
}
