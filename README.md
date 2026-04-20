# Blostem AI Marketing Engine

**Signal → Signed → Live in 7 days.**

An AI-powered B2B marketing engine for **Blostem** — an RBI-registered Technical Service Provider (TSP) whose SDK lets Indian fintechs launch Fixed Deposits, Recurring Deposits, UPI Credit Line, and Bonds in ~7 days with ~50 lines of code.

## The problem (from the hackathon brief)

> Blostem sells to enterprises — banks and fintech platforms — through a long, multi-stakeholder B2B cycle. **The problem: once a partner signs, activation stalls.** Build an AI-powered B2B marketing engine for Blostem itself: identify high-intent enterprise prospects from market signals, automate personalised outreach across the decision-making chain, nurture leads through compliance-aware sequences, and give the sales team intelligence on who to call and when — so the pipeline closes faster.

The brief calls out four pillars. Every one is a live n8n workflow in this repo — and the "activation stalls" problem is addressed head-on by the Sales Enablement pillar.

## How this repo maps to the brief

| Brief pillar                     | Workflow(s) in this repo                              | What it actually does                                                                                                         |
|----------------------------------|-------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------|
| **B2B Pipeline Intelligence**    | `blostem-scan-signals`                                | Scans Inc42, Entrackr, Google News India fintech RSS. Claude scores each signal 0–100 on Blostem buying intent + product fit. |
| **Enterprise Outreach Automation** | `blostem-enrich-dmu` → `blostem-generate-outreach`    | For each target, scrapes Google Search (Apify) to find the 4 decision-makers — CEO, Head of Product, CTO, CCO — then drafts a role-specific message for each one with Claude. That's the multi-stakeholder chain, automated. |
| **Compliance-Safe Sequences**    | `blostem-compliance-firewall` (sub-workflow)          | Every outbound draft is piped through an RBI/DPDP/SEBI firewall before a human sees it. Guaranteed-return language, false TSP claims, dark patterns, and DPDP violations are blocked or rewritten. The Outreach Generator only returns drafts that passed. |
| **Sales Enablement**             | `blostem-advance-activation` (+ ranked Pipeline output) | The direct answer to "activation stalls." Reads milestone status vs. days elapsed against Blostem's 7-day SLA, then tells the AM **who to call and when** — 24h action plan, copy-pasteable nudge for the partner CTO, weekly standup talk track, and a risk score. |

The **Unified Demo** tab runs all four end-to-end in one click, showing the full "Signal → Signed → Live in 7 days" arc.

---

## Architecture

```
┌───────────────────────────────────────────────────────────────────────┐
│                         React + Vite + Tailwind                       │
│                           (this repo, /src)                           │
└────────────────────────────┬──────────────────────────────────────────┘
                             │  fetch POST (JSON)
                             ▼
   ┌──────────────────────────────────────────────────────────────┐
   │                         n8n Cloud                            │
   │                                                              │
   │  ┌─────────────────────┐  ┌─────────────────────┐            │
   │  │ Pipeline            │  │ DMU Enricher        │            │
   │  │ Intelligence        │  │                     │            │
   │  │  RSS × 3 → Claude   │  │  Apify Google       │            │
   │  │  scoring            │  │  scrape → Claude    │            │
   │  └─────────────────────┘  │  role extraction    │            │
   │                           └─────────────────────┘            │
   │                                                              │
   │  ┌─────────────────────┐  ┌─────────────────────┐            │
   │  │ Outreach            │  │ Activation Tracker  │            │
   │  │ Generator           │──│                     │            │
   │  │  Claude drafts      │  │  Claude reads       │            │
   │  │         │           │  │  milestone status   │            │
   │  │         ▼           │  │  → AM plan + nudge  │            │
   │  │  Compliance         │  └─────────────────────┘            │
   │  │  Firewall           │                                     │
   │  │  (sub-workflow)     │                                     │
   │  └─────────────────────┘                                     │
   └──────────────────────────────────────────────────────────────┘
```

5 workflows total: 4 public webhooks + 1 Compliance Firewall sub-workflow invoked by the Outreach Generator.

---

## Running it locally

```bash
npm install
cp .env.example .env   # edit if you're pointing at a different n8n instance
npm run dev
```

Open http://localhost:5173. The project ships with a working `.env` pointed at the hackathon n8n instance, so **no backend setup is needed to demo** — just `npm install && npm run dev`.

## Repo layout

```
Blostem/
├── index.html               # Vite entry · Google Fonts preconnect
├── Blostem.html             # original Claude Design mockup (reference)
├── tailwind.config.js       # monochrome B&W light palette
├── .env / .env.example      # webhook URLs
├── README.md                # you are here
└── src/
    ├── main.jsx             # React entry
    ├── App.jsx              # sticky nav · tabs · footer (Blostem design port)
    ├── api.js               # thin fetch wrapper, auto-unwraps [{}] array responses
    ├── index.css            # Tailwind + ported Blostem design tokens (~700 lines)
    └── components/
        ├── ProductOverview.jsx  # full landing page: hero, pillars, steps, arch SVG, CTA
        ├── UnifiedFlow.jsx      # one-click end-to-end pipeline runner
        ├── PipelinePanel.jsx    # Pillar 1 detail view
        ├── DmuPanel.jsx         # Pillar 2 detail view
        ├── OutreachPanel.jsx    # Pillar 3 detail view + firewall diff
        └── ActivationPanel.jsx  # Pillar 4 detail view
```

---

## Design notes

- **State is hoisted in `App.jsx`** and panels are mounted-but-hidden via `className={tab === 'x' ? '' : 'hidden'}`. This preserves panel state when the user flips tabs mid-run.
- **`api.js` unwraps single-element arrays** returned by n8n Respond-to-Webhook nodes (`[{...}]` → `{...}`), so UI components can assume object shape.
- **Compliance firewall is a sub-workflow, not a separate webhook.** The Outreach Generator calls it per draft and only returns drafts that passed (or were rewritten to pass).
- **Design is a faithful port of `Blostem.html`** — a single-page mockup generated by Claude Design (Anthropic's prototype tool launched April 17, 2026). Monochrome B&W palette, Inter + Source Serif 4 + JetBrains Mono, `--section-pad: 140px` rhythm.

---

## Tech stack

- **Frontend**: React 18, Vite 5, Tailwind 3, `lucide-react`
- **Backend orchestration**: n8n Cloud (free tier), 5 workflows
- **LLM**: Claude Opus 4.7 via Anthropic API (node inside n8n)
- **Data sources**: Inc42 RSS, Entrackr RSS, Google News RSS (India fintech), Apify Google Search Scraper

---

## Compliance posture

Every outbound message is audited against:

- **RBI** — no guaranteed returns, no false TSP claims, deposits explicitly attributed to partner banks
- **DPDP** — opt-out language ("reply STOP"), no sensitive-category personal data
- **SEBI** — no personal investment advice, no return projections
- **Dark-pattern rules** — no fake urgency, no misleading scarcity

If a draft fails, the firewall returns the violation(s) and a compliant rewrite. The UI surfaces the diff so a human can sanity-check before sending.

---

## Why this actually solves the brief

- **"Identify high-intent enterprise prospects from market signals"** → Pipeline Intelligence pulls three real RSS feeds (not a static CSV) and Claude scores on intent, product-fit, and urgency. Only leads above the threshold reach the sales team.
- **"Automate personalised outreach across the decision-making chain"** → DMU Enricher resolves the full 4-role DMU (CEO / Head of Product / CTO / CCO) from public Google Search results, and the Outreach Generator drafts a different message *per role* — a CCO gets audit-readiness and KYC handoffs, a CTO gets SDK + sandbox + webhooks, a Head of Product gets revenue-per-MAU. One pipeline, four distinct pitches.
- **"Nurture leads through compliance-aware sequences"** → The Compliance Firewall is a **sub-workflow**, not a separate webhook — which means it runs on *every* message the system ever produces, not just the ones a human remembers to audit. A sequence can't drift out of compliance; the firewall is on the code path.
- **"Give the sales team intelligence on who to call and when, so the pipeline closes faster"** → This is the Activation Tracker. It's the workflow that directly addresses the brief's opening problem statement: *once a partner signs, activation stalls.* The tracker reads milestone state against Blostem's 7-day integration SLA and tells the AM exactly who to nudge (partner CTO by name), what to say (compliance-safe copy, pre-drafted), and when (next-24h action plan with a risk score). That's the "closes faster" loop, productised.
