// Runs the website's own calculation code (between the core markers in docs/index.html)
// on the exported data, for the selections given on stdin, and prints the results as JSON.
const fs = require('fs');
const path = require('path');
const root = path.resolve(__dirname, '..');
const html = fs.readFileSync(path.join(root, 'docs', 'original.html'), 'utf8');
const code = html.split('/* core:start */')[1].split('/* core:end */')[0];
const core = new Function(code + '; return core;')();
const meta = JSON.parse(fs.readFileSync(path.join(root, 'docs', 'data', 'meta.json'), 'utf8'));
const decode = b64 => { const b = Buffer.from(b64, 'base64'); return new Float32Array(new Uint8Array(b).buffer); };
const jobs = JSON.parse(fs.readFileSync(0, 'utf8'));
const cache = {};
const out = jobs.map(({ market, indicators }) => {
  const idx = meta.indices[market];
  const raw = cache[market] || (cache[market] = JSON.parse(fs.readFileSync(path.join(root, 'docs', 'data', idx.file), 'utf8')));
  const t = k => decode(raw[k]);
  const cols = indicators.flatMap(k => meta.indicators[k].rules).sort((a, b) => a - b);
  const main = core.test(t('turbulence_full'), raw.rows, raw.cols, cols);
  const shuf = core.test(t('shuffle_full'), raw.rows, raw.cols, cols);
  const chosen = core.pick(t('in_sample_real'), cols);
  const conf = core.test(t('turbulence_confirmation'), raw.rows, raw.cols, [chosen]);
  return { main: [main.p, meta.rules[main.rule].key], shuf: [shuf.p, meta.rules[shuf.rule].key],
           chosen: meta.rules[chosen].key, conf: conf.p, verdict: core.verdict(main.p, main.se, meta.alpha) };
});
process.stdout.write(JSON.stringify(out));
