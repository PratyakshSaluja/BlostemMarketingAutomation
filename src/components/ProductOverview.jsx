const ArrowIcon = ({ size = 14 }) => (
  <svg width={size} height={size} viewBox="0 0 14 14" fill="none" aria-hidden="true">
    <path d="M3 7H11M11 7L8 4M11 7L8 10" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);

export default function ProductOverview({ onLaunchDemo }) {
  return (
    <>
      {/* ───────── HERO (dark band) ───────── */}
      <section className="hero">
        <div className="container hero-inner">
          <div className="hero-copy">
            <div className="eyebrow">RBI-TSP Context · Hackathon 2026</div>
            <h1 className="h1">
              The AI revenue engine for India's <em>embedded-finance</em> partners.
            </h1>
            <p className="subline">Signal to signed to live in 7 days.</p>
            <div className="ctas">
              <button className="btn btn-primary" onClick={onLaunchDemo}>
                Run the live pipeline
                <span className="arrow"><ArrowIcon /></span>
              </button>
              <a className="btn btn-outline" href="#how">How it works</a>
            </div>
            <div className="trust-row" aria-label="Compliance and scope">
              <span><i className="dot" />RBI-TSP Context</span>
              <span><i className="dot" />SEBI aligned</span>
              <span><i className="dot" />DPDP compliant</span>
            </div>
          </div>

          <div className="hero-viz" aria-label="Live pipeline preview">
            <div className="viz-card">
              <div className="viz-chrome">
                <span className="dots" aria-hidden="true"><i /><i /><i /></span>
                <span>blostem · pipeline.run</span>
                <span className="live">Live</span>
              </div>
              <div className="viz-stage">
                <div className="pipe" role="list">
                  <div className="pipe-node done" role="listitem">
                    <span className="k">01</span>
                    <span className="t">Scan — Entrackr signal scored</span>
                    <span className="v">0.92</span>
                  </div>
                  <div className="pipe-node done" role="listitem">
                    <span className="k">02</span>
                    <span className="t">Enrich — 4 DMUs resolved</span>
                    <span className="v">LinkedIn × 4</span>
                  </div>
                  <div className="pipe-node active" role="listitem">
                    <span className="k">03</span>
                    <span className="t">Draft + Audit — Compliance Firewall</span>
                    <span className="v">auditing…</span>
                  </div>
                  <div className="pipe-node" role="listitem">
                    <span className="k">04</span>
                    <span className="t">Activate — 7-day milestone plan</span>
                    <span className="v">queued</span>
                  </div>
                </div>

                <div className="viz-meter">
                  <div className="row"><span>Compliance check</span><span>3 / 4 lines cleared</span></div>
                  <div className="bar"><i /></div>
                  <div className="cap">1 line rewritten: <b>"guaranteed returns" → "target yields"</b></div>
                </div>
              </div>
            </div>

            <div className="float-tag tl"><span className="bullet">✓</span>Built-in Compliance</div>
            <div className="float-tag tr"><span className="bullet">4</span>DMUs per lead</div>
            <div className="float-tag bl"><span className="bullet">7d</span>Integration SLA</div>
            <div className="float-tag br"><span className="bullet">0</span>Dark patterns</div>
          </div>
        </div>
      </section>

      {/* stat strip */}
      <section className="statstrip-wrap">
        <div className="container">
          <div className="statstrip" role="list">
            <div className="stat" role="listitem">
              <div className="n">5<span className="u">workflows</span></div>
              <div className="lbl">n8n workflows orchestrating the full pipeline</div>
            </div>
            <div className="stat" role="listitem">
              <div className="n">4<span className="u">per lead</span></div>
              <div className="lbl">Decision-makers enriched per account</div>
            </div>
            <div className="stat" role="listitem">
              <div className="n">7<span className="u">days</span></div>
              <div className="lbl">Integration SLA from signed to live</div>
            </div>
            <div className="stat" role="listitem">
              <div className="n">0<span className="u">ever</span></div>
              <div className="lbl">Guaranteed-return claims shipped to inboxes</div>
            </div>
          </div>
        </div>
      </section>

      {/* ───────── PROBLEM ───────── */}
      <section id="product" className="sect">
        <div className="container">
          <div className="section-head">
            <div>
              <div className="eyebrow">The Problem</div>
              <h2 className="h2">Embedded-finance revenue is hard for reasons most tools ignore.</h2>
            </div>
            <p className="copy">Selling into Indian fintechs isn't a spray-and-pray outbound motion. The committee is wide, every line is regulated, and a slow first week can kill a signed contract.</p>
          </div>

          <div className="prob-grid">
            <article className="prob-card">
              <div className="num">01 · Committee</div>
              <h3>4 decision-makers per deal</h3>
              <p>Product, risk, compliance, and growth all have veto power. Miss one and the deal stalls indefinitely.</p>
            </article>
            <article className="prob-card">
              <div className="num">02 · Regulation</div>
              <h3>Every line is regulated (RBI/SEBI/DPDP)</h3>
              <p>One "assured returns" phrase in a cold email is a regulator-facing liability, not a copy tweak.</p>
            </article>
            <article className="prob-card">
              <div className="num">03 · Velocity</div>
              <h3>7 days to live or the contract stalls</h3>
              <p>Momentum dies fast post-signing. Week one is when integration debt and competing priorities pile on.</p>
            </article>
          </div>
        </div>
      </section>

      {/* ───────── FOUR PILLARS ───────── */}
      <section className="sect">
        <div className="container">
          <div className="section-head">
            <div>
              <div className="eyebrow">Product · Four Pillars</div>
              <h2 className="h2">A revenue engine shaped to India, not retrofitted to it.</h2>
            </div>
            <p className="copy">Four workflows with one job each. Each pillar is independently auditable and independently replaceable — because regulated infrastructure has to be.</p>
          </div>

          <div className="pillars">
            <article className="pillar">
              <div className="eyebrow">Pillar 01</div>
              <div className="icon" aria-hidden="true">
                <svg width="18" height="18" viewBox="0 0 18 18" fill="none"><path d="M2 4.5h14M2 9h14M2 13.5h9" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" /></svg>
              </div>
              <h3>Pipeline Intelligence</h3>
              <p>RSS ingestion across Google News and Entrackr with Claude scoring buyer intent on every signal, not every keyword.</p>
              <div className="meta">RSS + CLAUDE · SIGNAL → SCORE</div>
            </article>

            <article className="pillar">
              <div className="eyebrow">Pillar 02</div>
              <div className="icon" aria-hidden="true">
                <svg width="18" height="18" viewBox="0 0 18 18" fill="none"><circle cx="6" cy="6" r="2.2" stroke="currentColor" strokeWidth="1.4" /><circle cx="12.5" cy="6" r="2.2" stroke="currentColor" strokeWidth="1.4" /><path d="M2 14.5c0-2.2 1.8-4 4-4s4 1.8 4 4M8.5 14.5c0-2.2 1.8-4 4-4s4 1.8 4 4" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" /></svg>
              </div>
              <h3>DMU Enrichment</h3>
              <p>Perplexity finds the four real decision-makers per account with LinkedIn handles, not guessed titles.</p>
              <div className="meta">PERPLEXITY · DMU × 4</div>
            </article>

            <article className="pillar">
              <div className="eyebrow">Pillar 03</div>
              <div className="icon" aria-hidden="true">
                <svg width="18" height="18" viewBox="0 0 18 18" fill="none"><path d="M9 1.5L15 4v4.5c0 3.5-2.5 6.5-6 8-3.5-1.5-6-4.5-6-8V4l6-2.5z" stroke="currentColor" strokeWidth="1.4" strokeLinejoin="round" /></svg>
              </div>
              <h3>Compliance Firewall</h3>
              <p>A dedicated sub-workflow rewrites or blocks every line that violates RBI, SEBI, or DPDP rules before send.</p>
              <div className="meta">SUB-WORKFLOW · REWRITE / BLOCK</div>
            </article>

            <article className="pillar">
              <div className="eyebrow">Pillar 04</div>
              <div className="icon" aria-hidden="true">
                <svg width="18" height="18" viewBox="0 0 18 18" fill="none"><path d="M9 2v7l4.5 2.5" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" /><circle cx="9" cy="9" r="7" stroke="currentColor" strokeWidth="1.4" /></svg>
              </div>
              <h3>Activation Coach</h3>
              <p>Post-signing, a 7-day milestone tracker nudges integration steps so the contract reaches production, not a queue.</p>
              <div className="meta">MILESTONE TRACKER · T+7</div>
            </article>
          </div>
        </div>
      </section>

      {/* ───────── HOW IT WORKS ───────── */}
      <section id="how" className="sect">
        <div className="container">
          <div className="section-head">
            <div>
              <div className="eyebrow">How it works</div>
              <h2 className="h2">Four steps. One pipeline. No manual hand-offs.</h2>
            </div>
            <p className="copy">A single run moves a news item all the way to a compliance-cleared outreach sequence and a post-signing activation plan.</p>
          </div>

          <div className="steps">
            <div className="step">
              <div className="num">01</div>
              <h3>Scan</h3>
              <p>Ingest RSS signals across Google News and Entrackr. Score intent with Claude.</p>
              <div className="arrow-right" aria-hidden="true" />
            </div>
            <div className="step">
              <div className="num">02</div>
              <h3>Enrich</h3>
              <p>Perplexity resolves 4 decision-makers per account with verified LinkedIn handles.</p>
              <div className="arrow-right" aria-hidden="true" />
            </div>
            <div className="step">
              <div className="num">03</div>
              <h3>Draft + Audit</h3>
              <p>Generate outreach, then pass every line through the Compliance Firewall sub-workflow.</p>
              <div className="arrow-right" aria-hidden="true" />
            </div>
            <div className="step">
              <div className="num">04</div>
              <h3>Activate</h3>
              <p>Post-signing, the 7-day tracker moves milestones from kickoff to live integration.</p>
            </div>
          </div>
        </div>
      </section>

      {/* ───────── ARCHITECTURE ───────── */}
      <section id="architecture" className="sect">
        <div className="container">
          <div className="section-head">
            <div>
              <div className="eyebrow">Architecture</div>
              <h2 className="h2">Five n8n workflows. One audit trail.</h2>
            </div>
            <p className="copy">The Compliance Firewall is modeled as a sub-workflow so every outreach line is evaluated the same way, every run. Signals flow left-to-right; nothing reaches send without passing through it.</p>
          </div>

          <div className="arch-card">
            <div className="arch-head">
              <div className="t">n8n · orchestration graph</div>
              <div className="t">5 nodes · 1 sub-workflow</div>
            </div>

            <div className="arch-diagram" aria-label="Architecture diagram of five n8n workflows">
              <svg viewBox="0 0 1000 420" preserveAspectRatio="none" aria-hidden="true">
                <defs>
                  <marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
                    <path d="M0,0 L10,5 L0,10 z" fill="#0a0a0a" />
                  </marker>
                  <marker id="arrLight" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
                    <path d="M0,0 L10,5 L0,10 z" fill="#a3a3a3" />
                  </marker>
                </defs>
                <path d="M 200 90 C 260 90, 260 90, 310 90" stroke="#0a0a0a" strokeWidth="1.4" fill="none" markerEnd="url(#arr)" />
                <path d="M 500 90 C 560 90, 560 90, 610 90" stroke="#0a0a0a" strokeWidth="1.4" fill="none" markerEnd="url(#arr)" />
                <path d="M 800 90 C 860 90, 860 90, 910 90" stroke="#0a0a0a" strokeWidth="1.4" fill="none" markerEnd="url(#arr)" />
                <path d="M 700 150 C 700 220, 500 220, 500 300" stroke="#0a0a0a" strokeWidth="1.4" fill="none" markerEnd="url(#arr)" strokeDasharray="4 4" />
                <path d="M 620 330 C 540 330, 620 200, 640 170" stroke="#a3a3a3" strokeWidth="1.2" fill="none" markerEnd="url(#arrLight)" strokeDasharray="3 3" />

                <text x="255" y="80" fontFamily="JetBrains Mono, monospace" fontSize="10" fill="#737373" letterSpacing="1">score</text>
                <text x="555" y="80" fontFamily="JetBrains Mono, monospace" fontSize="10" fill="#737373" letterSpacing="1">dmu</text>
                <text x="855" y="80" fontFamily="JetBrains Mono, monospace" fontSize="10" fill="#737373" letterSpacing="1">signed</text>
                <text x="520" y="240" fontFamily="JetBrains Mono, monospace" fontSize="10" fill="#737373" letterSpacing="1">audit</text>
                <text x="560" y="275" fontFamily="JetBrains Mono, monospace" fontSize="10" fill="#a3a3a3" letterSpacing="1">rewrite / block</text>
              </svg>

              <div className="node" style={{ left: '2%', top: '14%' }}>
                <div className="cap">01 · Ingest</div>
                <div className="nm">Pipeline Intelligence</div>
              </div>
              <div className="node" style={{ left: '30%', top: '14%' }}>
                <div className="cap">02 · Enrich</div>
                <div className="nm">DMU Enricher</div>
              </div>
              <div className="node" style={{ left: '60%', top: '14%' }}>
                <div className="cap">03 · Compose</div>
                <div className="nm">Outreach Generator</div>
              </div>
              <div className="node" style={{ left: '88%', top: '14%' }}>
                <div className="cap">04 · Activate</div>
                <div className="nm">Activation Tracker</div>
              </div>
              <div className="node highlight" style={{ left: '44%', top: '66%' }}>
                <div className="cap">Sub-workflow</div>
                <div className="nm">Compliance Firewall</div>
              </div>
            </div>

            <p className="arch-notes">
              The graph runs on n8n Cloud. Pipeline Intelligence ingests RSS from Google News and Entrackr, then Claude scores intent. DMU Enricher calls Perplexity Sonar-Pro to resolve four decision-makers per account with verified LinkedIn handles. Outreach Generator drafts sequences, but every line passes through the Compliance Firewall sub-workflow before send — it rewrites or blocks anything that violates RBI, SEBI, or DPDP. Post-signing, Activation Tracker drives the 7-day milestone plan until the integration is live in production.
            </p>
          </div>
        </div>
      </section>

      {/* ───────── COMPLIANCE ───────── */}
      <section className="sect">
        <div className="container">
          <div className="comp-wrap">
            <div>
              <div className="eyebrow">Compliance</div>
              <h2 className="h2" style={{ marginTop: 20 }}>Nothing non-compliant reaches a partner's inbox.</h2>
              <p className="lead" style={{ marginTop: 24 }}>The Compliance Firewall is a dedicated sub-workflow, not a post-hoc check. Outreach can't ship until it clears.</p>
            </div>
            <div className="comp-list">
              <div className="comp-item">
                <div className="chk" aria-hidden="true">
                  <svg width="12" height="12" viewBox="0 0 12 12" fill="none"><path d="M2.5 6.2L5 8.7L9.5 3.8" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" /></svg>
                </div>
                <div className="txt">Zero guaranteed-return language.</div>
                <div className="tag">RBI</div>
              </div>
              <div className="comp-item">
                <div className="chk" aria-hidden="true">
                  <svg width="12" height="12" viewBox="0 0 12 12" fill="none"><path d="M2.5 6.2L5 8.7L9.5 3.8" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" /></svg>
                </div>
                <div className="txt">Zero dark patterns in CTAs or copy.</div>
                <div className="tag">DPDP</div>
              </div>
              <div className="comp-item">
                <div className="chk" aria-hidden="true">
                  <svg width="12" height="12" viewBox="0 0 12 12" fill="none"><path d="M2.5 6.2L5 8.7L9.5 3.8" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" /></svg>
                </div>
                <div className="txt">Zero misleading TSP claims about scope or licensure.</div>
                <div className="tag">SEBI</div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* ───────── TECH STACK ───────── */}
      <section id="tech" className="sect">
        <div className="container">
          <div className="section-head">
            <div>
              <div className="eyebrow">Tech stack</div>
              <h2 className="h2">Boring infrastructure, disciplined choices.</h2>
            </div>
            <p className="copy">Every component is chosen so the pipeline is auditable end-to-end — from the RSS feed to the rendered line in a partner's inbox.</p>
          </div>

          <div className="tech-grid">
            <div className="chip"><div className="lbl">Orchestration</div><div className="val">n8n Cloud</div></div>
            <div className="chip"><div className="lbl">Language models</div><div className="val">Claude Sonnet 4.5 + Haiku 4.5</div></div>
            <div className="chip"><div className="lbl">Research</div><div className="val">Perplexity Sonar-Pro</div></div>
            <div className="chip"><div className="lbl">Signal sources</div><div className="val">Google News + Entrackr RSS</div></div>
            <div className="chip"><div className="lbl">Frontend</div><div className="val">React 18 + Vite + Tailwind</div></div>
            <div className="chip"><div className="lbl">Policy layer</div><div className="val">RBI-TSP / DPDP / SEBI rules</div></div>
          </div>
        </div>
      </section>

      {/* ───────── FINAL CTA ───────── */}
      <section id="launch" className="sect" style={{ borderBottom: 0 }}>
        <div className="container">
          <div className="final-cta">
            <div className="eyebrow no-rule" style={{ justifyContent: 'center' }}>Live demo · End-to-end</div>
            <h2>See the pipeline run live.</h2>
            <button className="btn btn-primary" onClick={onLaunchDemo} style={{ height: 52, padding: '0 26px', fontSize: '15.5px' }}>
              Launch unified demo
              <span className="arrow"><ArrowIcon /></span>
            </button>
          </div>
        </div>
      </section>
    </>
  );
}
