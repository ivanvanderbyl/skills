import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';
import { closeSync, cpSync, mkdirSync, mkdtempSync, openSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { parseArgs } from 'node:util';
import { projects, prompts, type Case } from './fixtures.ts';

const here = import.meta.dirname;
const root = resolve(here, '../..');
const baseline = '3525d47ce247d76049e29e9bed9a5cac1f6066a8';
const skills = ['reflex-pattern', 'designing-interfaces', 'user-interface', 'duo-pattern'];
const { values } = parseArgs({ options: {
  check: { type: 'boolean' }, live: { type: 'boolean' }, output: { type: 'string' },
  astra: { type: 'string' }, sol: { type: 'string' }, effort: { type: 'string', default: 'medium' },
  seed: { type: 'string', default: '17' },
} });

function command(cwd: string, file: string, ...args: string[]) {
  return execFileSync(file, args, { cwd, timeout: 60000, encoding: 'utf8', maxBuffer: 16e6 }).trim();
}

function save(dir: string, name: string, value: unknown) {
  writeFileSync(join(dir, name), typeof value === 'string' ? value : JSON.stringify(value, null, 2));
}

function prepare(work: string, task: Case, revision: string) {
  const dest = join(work, '.agents');
  mkdirSync(dest, { recursive: true });
  for (const [name, content] of Object.entries(projects[task])) save(work, name, content);
  const archive = execFileSync('git', ['archive', revision, ...skills.map(s => 'skills/' + s)],
    { cwd: root, maxBuffer: 8e6 });
  execFileSync('tar', ['-xf', '-', '-C', dest], { input: archive });
  rmSync(join(dest, 'skills/reflex-pattern/field-log.md'), { force: true });
  const scripts = 'skills/reflex-pattern/scripts';
  cpSync(join(root, scripts), join(dest, scripts), { recursive: true, filter: path => !path.includes('__pycache__') });
  command(work, 'git', 'init', '-q');
  command(work, 'git', 'add', '-f', '.');
  command(work, 'git', '-c', 'user.name=Fixture', '-c', 'user.email=test@example.invalid', 'commit', '-qm', 'Seed project');
  assert.equal(command(work, 'git', 'status', '--porcelain'), '');
  return command(work, 'git', 'rev-parse', 'HEAD');
}

function journeys(source: string, folder: string, task?: Case) {
  const name = task === 'resume' ? 'composer' : task;
  const output = mkdtempSync(join(here, '.e2e/eval-'));
  try {
    const args = ['run', 'checks.e2e.ts', '--retries', '0', '--output', output];
    if (name) args.push('--grep', name);
    const result = spawnSync(join(here, 'node_modules/.bin/e2e'), args, {
      cwd: here, env: { ...process.env, AMP_FIXTURES: source }, timeout: 120000, encoding: 'utf8',
    });
    save(folder, 'e2e.log', result.stdout + result.stderr);
    if (result.error) throw result.error;
    if (!task) {
      const { run } = JSON.parse(readFileSync(join(output, 'report.json'), 'utf8'));
      assert.deepEqual(run.results.map((r: { titlePath: string[] }) => r.titlePath[0]).sort(),
        ['chip', 'composer', 'resize']);
      const broken = source === 'seed';
      assert.equal(result.status, broken ? 1 : 0);
      for (const r of run.results) {
        assert.equal(r.status, broken ? 'failed' : 'passed');
        if (broken) assert.equal(r.attempts[0].error.code, 'ASSERTION_FAILED');
        assert(r.attempts[0].steps.some((s: { api: string }) => s.api === 'app.screenshot'));
      }
      console.log(source, broken ? '3 expected assertion failures' : '3 journeys passed');
    }
    return result.status;
  } finally {
    cpSync(output, join(folder, 'e2e'), { recursive: true });
    rmSync(output, { recursive: true, force: true });
  }
}

function execute(folder: string, work: string, task: Case, model: string, base: string) {
  const sources = command(work, 'amp', 'skills', 'list', '--json');
  save(folder, 'sources.json', sources);
  JSON.parse(sources);
  for (const name of skills) assert(sources.includes(join(work, '.agents/skills', name)), 'Missing ' + name);
  const args = ['--visibility', 'private', '--model', model, '--effort', values.effort, '--stream-json', '-x', prompts[task]];
  save(folder, 'command.json', ['amp', ...args]);
  const logs = ['response.jsonl', 'errors.log'].map(name => openSync(join(folder, name), 'w'));
  const start = Date.now();
  const result = spawnSync('amp', args, { cwd: work, stdio: ['ignore', logs[0], logs[1]], timeout: 1200000 });
  logs.forEach(fd => closeSync(fd));
  const seconds = (Date.now() - start) / 1000;
  save(folder, 'status.txt', command(work, 'git', 'status', '--short', '-uall'));
  save(folder, 'changes.diff', command(work, 'git', 'diff', base));
  const e2eExit = ['groups', 'review'].includes(task) ? undefined : journeys(work, folder, task);
  save(folder, 'results.json', { seconds, exit: result.status, base, e2eExit });
  if (result.error) throw result.error;
  assert.equal(result.status, 0, 'Check ' + folder + '/errors.log');
}

function run(out: string) {
  const candidate = command(root, 'git', 'rev-parse', 'HEAD');
  const cells = (Object.keys(prompts) as Case[]).flatMap(task =>
    [values.astra ?? 'astra', values.sol ?? 'sol'].flatMap(model =>
      [baseline, candidate].map(revision => ({ task, model, revision }))));
  let seed = Number(values.seed);
  assert(Number.isInteger(seed));
  for (let i = cells.length - 1; i > 0; i--) {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    const j = seed % (i + 1);
    [cells[i], cells[j]] = [cells[j], cells[i]];
  }
  save(out, 'key.json', cells);
  const inputs = new Map<Case, string>();
  for (const [i, { task, model, revision }] of cells.entries()) {
    const folder = join(out, String(i).padStart(2, '0'));
    const work = join(folder, 'project');
    const base = prepare(work, task, revision);
    const fingerprint = command(work, 'git', 'ls-files', '-s', '--', '.', ':(exclude).agents');
    if (inputs.has(task)) assert.equal(inputs.get(task), fingerprint);
    inputs.set(task, fingerprint);
    if (values.live) execute(folder, work, task, model, base);
  }
  console.log(cells.length, values.live ? 'live runs completed' : 'clean workspaces checked');
  if (values.check) for (const source of ['seed', 'control']) {
    const folder = join(out, source);
    mkdirSync(folder);
    journeys(source, folder);
  }
}

assert(Boolean(values.check) !== Boolean(values.live), 'Choose --check or --live');
mkdirSync(join(here, '.e2e'), { recursive: true });
if (values.live) {
  assert(values.astra && values.sol && values.astra !== values.sol, 'Supply distinct --astra and --sol IDs');
  assert(values.output, 'Specify a new --output directory');
  const out = resolve(values.output);
  assert(out !== root && !out.startsWith(root + '/'), 'Store results outside the repository');
  assert(process.env.AMP_API_KEY || !command(root, 'amp', 'account', 'list').includes('No saved accounts'),
    'Sign in to Amp first');
  mkdirSync(out, { mode: 0o700 });
  save(out, 'version.txt', command(root, 'amp', '--version'));
  run(out);
} else {
  const out = mkdtempSync(join(tmpdir(), 'amp-eval-'));
  try { run(out); } finally { rmSync(out, { recursive: true, force: true }); }
}
