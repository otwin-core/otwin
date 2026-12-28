// Run after python tutorials/build.py 10. D3 is a build tool, not a browser dependency.
import { readFileSync, writeFileSync } from 'node:fs';
import { scaleBand, scaleLinear, format, range } from 'd3';

const notebook = JSON.parse(readFileSync(new URL('../examples/10_from_model_to_twin.ipynb', import.meta.url)));
const cell = notebook.cells.findLast(c => c.cell_type === 'code');
const [header, ...lines] = cell.outputs.find(x => x.name === 'stdout').text.join('').trim().split('\n');
const keys = header.trim().split(/\s+/);
const rows = lines.map(line => {
  const values = line.trim().split(/\s+/);
  const row = Object.fromEntries(keys.map((key,i) => [key, Number(values[i])]));
  if (![row.shift, row.coverage, row.known].every(Number.isFinite)) throw Error('Invalid tutorial output');
  return row;
});
const floor = Number(notebook.cells.map(c=>c.source.join('')).join('\n').match(/^MIN_COVERAGE = ([0-9.]+)/m)[1]);
const pct = format('.1%');
const x = scaleBand().domain(rows.map(d=>d.shift)).range([90,790]).padding(0.38);
const y = scaleLinear().domain([0,1]).range([325,96]);
const svg = [`<svg xmlns="http://www.w3.org/2000/svg" width="880" height="416" viewBox="0 0 880 416" font-family="Helvetica Neue, Liberation Sans, Arial, sans-serif" fill="#1d1d1f" role="img">
<title>Water tower forecast coverage under inflow error</title>
<desc>Simulated coverage pooled across forecast horizons from ten minutes to six hours. ${rows.map(d=>format('.0%')(d.shift)+' extra inflow: '+pct(d.coverage)).join('. ')}.</desc>
<rect width="880" height="416" fill="white"/>
<text x="32" y="40" font-weight="700" font-size="26">A small inflow error can invalidate the forecast interval</text>
<text x="32" y="70" font-size="17" fill="#515154">Simulated water tower · Empirical coverage across 36 horizons, 10 min to 6 h</text>`];
for (const tick of range(0,1.01,0.25)) {
  svg.push(`<path d="M92 ${y(tick)}H791" stroke="#d2d2d7"/>
  <text x="80" y="${y(tick)+5}" text-anchor="end" font-family="monospace" font-size="15" fill="#515154">${format('.0%')(tick)}</text>`);
}
for (const d of rows) {
  const left=x(d.shift), cx=left+x.bandwidth()/2, top=y(d.coverage);
  svg.push(`<rect x="${left}" y="${top}" width="${x.bandwidth()}" height="${y(0)-top}" fill="#7a2ffc"/>
  <g font-size="18" font-family="monospace" text-anchor="middle">
  <text x="${cx}" y="${d.coverage>0.8 ? top+44 : top-10}" fill="${d.coverage>0.8 ? 'white':'#1d1d1f'}" font-weight="700">${pct(d.coverage)}</text>
  <text x="${cx}" y="354">${d.shift?'+':''}${format('.0%')(d.shift)}</text></g>`);
}
svg.push(`<path d="M92 ${y(floor)}H791" stroke="#b45309" stroke-dasharray="6 4" stroke-width="2"/>
<text x="800" y="${y(floor)+5}" font-size="16" fill="#b45309">${format('.0%')(floor)}</text>
<text x="440" y="393" font-size="18" text-anchor="middle">Actual inflow above the pump schedule</text>
</svg>\n`);
writeFileSync(new URL('images/inflow.svg',import.meta.url),svg.join('\n'));
