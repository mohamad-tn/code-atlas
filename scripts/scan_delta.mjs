#!/usr/bin/env node
/**
 * Code Atlas Incremental Delta Scanner (Node.js 18+, Zero External Dependencies)
 * Fallback for environments without Python 3 (e.g., Next.js / Angular workspaces).
 */

import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';

const IGNORE_DIRS = new Set([
  '.git', '.code-atlas', 'node_modules', 'bin', 'obj', 'dist',
  'build', '.next', '.angular', '__pycache__', '.venv', 'venv', 'coverage'
]);
const CODE_EXTS = new Set(['.py', '.ts', '.tsx', '.js', '.jsx', '.cs', '.go', '.proto']);

function parseArgs(argv) {
  const args = { root: '.', outputPr: '', quiet: false };
  for (let i = 2; i < argv.length; i++) {
    if (argv[i] === '--root' && argv[i + 1]) args.root = argv[++i];
    else if (argv[i] === '--output-pr' && argv[i + 1]) args.outputPr = argv[++i];
    else if (argv[i] === '--quiet') args.quiet = true;
  }
  return args;
}

function sha256(filePath) {
  const data = fs.readFileSync(filePath);
  return crypto.createHash('sha256').update(data).digest('hex');
}

function detectFramework(relPath, content) {
  const p = relPath.toLowerCase();
  if (p.endsWith('.cs')) {
    return (content.includes('AppService') || content.includes('Volo.Abp') || content.includes('DomainService'))
      ? 'ABP / ASP.NET' : 'C# / .NET';
  }
  if (['.ts', '.tsx', '.js', '.jsx'].some(e => p.endsWith(e))) {
    if (content.includes("'use client'") || content.includes('"use client"') || content.includes("'use server'") || p.includes('/app/')) return 'Next.js';
    if (content.includes('@Injectable') || content.includes('@Component') || p.endsWith('.component.ts') || p.endsWith('.service.ts')) return 'Angular';
    return 'TypeScript/JS';
  }
  if (p.endsWith('.go')) return 'Go';
  if (p.endsWith('.py')) return 'Python';
  if (p.endsWith('.proto')) return 'Protobuf';
  return 'Other';
}

function extractSymbols(relPath, content) {
  const symbols = [], imports = new Set(), events = new Set();
  const lines = content.split(/\r?\n/);
  const fnRe = /^\s*(?:export\s+)?(?:async\s+)?(?:function|def|func)\s+(\w+)|^\s*(?:public|private|protected|internal)\s+(?:async\s+)?[\w<>\[\],\s?]+\s+(\w+)\s*\(|^\s*(?:export\s+)?(?:class|message|service|rpc)\s+(\w+)/;
  const impRe = /(?:from\s+['"]([^'"]+)['"]|^\s*using\s+([\w.]+);|^\s*import\s+([\w.]+))/;
  const evtRe = /(?:PublishAsync\s*\(\s*new\s+(\w+Eto)|IDistributedEventHandler<(\w+)>|emit\(\s*['"]([^'"]+)['"])/;

  lines.forEach((line, idx) => {
    const mFn = line.match(fnRe);
    if (mFn) {
      const name = mFn[1] || mFn[2] || mFn[3];
      if (name && symbols.length < 30) symbols.push({ name, line: idx + 1, signature: line.trim().slice(0, 120) });
    }
    const mImp = line.match(impRe);
    if (mImp && imports.size < 30) imports.add(mImp[1] || mImp[2] || mImp[3]);
    const mEvt = line.match(evtRe);
    if (mEvt && events.size < 15) events.add(mEvt[1] || mEvt[2] || mEvt[3]);
  });
  return { symbols, imports: [...imports].sort(), events: [...events].sort() };
}

function checkDrift(relPath, content, framework) {
  const warnings = [];
  if (framework === 'ABP / ASP.NET' && relPath.includes('AppService') && /private\s+readonly\s+\w*DbContext\b/.test(content)) {
    warnings.push('ABP Boundary Violation: AppService injects DbContext directly instead of IRepository or EventBus.');
  }
  if (framework === 'Angular' && relPath.endsWith('.component.ts') && content.includes('HttpClient')) {
    warnings.push('Angular Drift: Component injects HttpClient directly instead of delegating to a Service or Store.');
  }
  if (framework === 'Next.js' && (content.includes("'use client'") || content.includes('"use client"')) && content.toLowerCase().includes('prisma')) {
    warnings.push('Next.js Boundary Violation: Client component references server-only module.');
  }
  return warnings;
}

function walk(dir, root, out = {}) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    if (entry.isDirectory()) {
      if (!IGNORE_DIRS.has(entry.name)) walk(path.join(dir, entry.name), root, out);
    } else if (CODE_EXTS.has(path.extname(entry.name).toLowerCase())) {
      const full = path.join(dir, entry.name);
      const rel = path.relative(root, full).split(path.sep).join('/');
      out[rel] = full;
    }
  }
  return out;
}

const args = parseArgs(process.argv);
const root = path.resolve(args.root);
const atlasDir = path.join(root, '.code-atlas');
fs.mkdirSync(atlasDir, { recursive: true });
const graphPath = path.join(atlasDir, 'graph.json');
const deltaPath = path.join(atlasDir, 'delta-pending.json');

let graph = { schema_version: '2.0.0', updated_at: '', stats: {}, nodes: {}, edges: [], sessions: [] };
if (fs.existsSync(graphPath)) {
  try { graph = JSON.parse(fs.readFileSync(graphPath, 'utf8')); } catch {}
}
const nodes = graph.nodes || {};
const currentFiles = walk(root, root);
const added = [], modified = [], deleted = [];

for (const rel of Object.keys(nodes)) {
  if (!currentFiles[rel]) {
    deleted.push(rel);
    delete nodes[rel];
  }
}

for (const [rel, full] of Object.entries(currentFiles)) {
  const hash = sha256(full);
  const prev = nodes[rel];
  if (!prev || prev.sha256 !== hash) {
    const content = fs.readFileSync(full, 'utf8');
    const framework = detectFramework(rel, content);
    const { symbols, imports, events } = extractSymbols(rel, content);
    const drift = checkDrift(rel, content, framework);
    nodes[rel] = {
      file: rel,
      sha256: hash,
      framework,
      symbols,
      imports,
      events,
      drift_warnings: drift,
      churn_count: prev ? (prev.churn_count || 0) + 1 : 1,
      pm_summary: prev ? prev.pm_summary || '' : '',
      qa_notes: prev ? prev.qa_notes || '' : ''
    };
    if (!prev) added.push(rel);
    else modified.push(rel);
  }
}

const total = Object.keys(currentFiles).length;
const changed = added.length + modified.length + deleted.length;
const savings = total ? Math.max(0, Math.round((1 - (added.length + modified.length) / total) * 100)) : 100;

graph.updated_at = new Date().toISOString();
graph.stats = { total_files: total, last_delta_files: changed, token_savings_pct: savings };
graph.nodes = nodes;
if (changed > 0) {
  graph.sessions = [...(graph.sessions || []), { timestamp: graph.updated_at, added, modified, deleted }].slice(-20);
}

fs.writeFileSync(graphPath, JSON.stringify(graph, null, 2), 'utf8');
fs.writeFileSync(deltaPath, JSON.stringify({
  stats: graph.stats,
  added: added.map(f => nodes[f]),
  modified: modified.map(f => nodes[f]),
  deleted
}, null, 2), 'utf8');

if (args.outputPr) {
  const lines = [
    '### Code Atlas Impact Summary',
    `- **Scanned Delta:** ${added.length + modified.length} / ${total} files (${savings}% token savings)`,
    `- **Added:** ${added.length} | **Modified:** ${modified.length} | **Deleted:** ${deleted.length}`
  ];
  fs.writeFileSync(args.outputPr, lines.join('\n') + '\n', 'utf8');
}

if (!args.quiet) {
  console.log(`[Code Atlas] Total: ${total} | Added: ${added.length} | Modified: ${modified.length} | Deleted: ${deleted.length} | Token Savings: ${savings}%`);
}
