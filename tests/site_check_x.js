// Runs the extended website's own calculation code (between the core markers in docs/index.html)
// on the exported data in docs/x/, for the selections given on stdin, and prints the results as JSON.
const fs = require('fs');
const path = require('path');
const root = path.resolve(__dirname, '..');
const html = fs.readFileSync(path.join(root, 'docs', 'index.html'), 'utf8');
const code = html.split('/* core:start */')[1].split('/* core:end */')[0];
const core = new Function(code + '; return core;')();
const meta = JSON.parse(fs.readFileSync(path.join(root, 'docs', 'x', 'meta.json'), 'utf8'));
const R = meta.n_simulations + 1, C = meta.rules.length;
const load = (stem, name) => { const b = fs.readFileSync(path.join(root, 'docs', 'x', stem, name + '.bin')); return new Float32Array(b.buffer, b.byteOffset, b.length / 4); };
const jobs = JSON.parse(fs.readFileSync(0, 'utf8'));
const out = jobs.map(({ market, mode, cols: want }) => {
  const m = meta.markets[market], v = mode === 'index' ? m : m.etf;
  const cols = want.filter(c => v.available[c]).sort((a, b) => a - b);
  if (!cols.length) return null;                     // the page asks for another choice instead
  const names = mode === 'index' ? ['turbulence', 'shuffle', 'wild'] : ['etf'];
  const tests = names.map(n => core.test(load(m.stem, n), R, C, cols));
  const strict = core.strict(tests, meta.alpha);
  const chosen = core.pick(v.in_sample_real, cols);
  const conf = core.test(load(m.stem, mode === 'index' ? 'confirm' : 'etf_confirm'), R, C, [chosen]);
  return { cols, tests: tests.map(t => [t.p, meta.rules[t.rule].key]), strict: [strict.v, strict.p],
           chosen: meta.rules[chosen].key, conf: conf.p, detect: core.detect(names.map(n => load(m.stem, n)), R, C, cols, meta.strict_p_line) };
});
process.stdout.write(JSON.stringify(out));
