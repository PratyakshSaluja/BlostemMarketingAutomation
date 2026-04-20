import fs from 'fs';
const p = 'C:/Users/praty/.claude/projects/C--Users-praty-OneDrive-Desktop-hackathon-Blostem/371e7f23-52af-4421-ac94-33e3ccbb0839/tool-results/mcp-claude_ai_n8n-get_execution-1776682054547.txt';
const d = JSON.parse(fs.readFileSync(p, 'utf8'));
console.log('status:', d.execution.status);
console.log('error:', d.data?.resultData?.error?.message);
console.log('last:', d.data?.resultData?.lastNodeExecuted);
console.log('nodes:', Object.keys(d.data?.resultData?.runData || {}));
for (const [k, v] of Object.entries(d.data?.resultData?.runData || {})) {
  const run = v[0];
  const ok = run?.executionStatus;
  const count = run?.data?.main?.[0]?.length;
  console.log(`  ${k}: ${ok} · items=${count} · err=${run?.error?.message || ''}`);
}
const rank = d.data?.resultData?.runData?.['Rank + Shape Leads'];
if (rank) console.log('rank items first:', JSON.stringify(rank[0]?.data?.main?.[0]?.[0]?.json || 'empty').slice(0, 400));
const sc = d.data?.resultData?.runData?.['Score Signal For Blostem Fit'];
if (sc) console.log('score first output:', JSON.stringify(sc[0]?.data?.main?.[0]?.[0]?.json || 'empty').slice(0, 400));
