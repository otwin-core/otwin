// Generate with the same D3 installation as tutorials/inflow.mjs.
import { scaleBand } from 'd3';
import { writeFileSync } from 'node:fs';

const stages = [
  ['Physical model', 'Connect components', 'Apply conservation laws'],
  ['Learn from data', 'Estimate parameters', 'Check identifiability'],
  ['Validation', 'Test on unseen data', 'Measure interval coverage'],
];
const x = scaleBand().domain(stages.map(d => d[0])).range([32,1068]).paddingInner(.095);
const parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="384" font-family="Arial, sans-serif" fill="#162b40"><rect width="1100" height="384" fill="white"/>'];
function text(x,y,s,size=21,anchor='middle',bold=400,color='#162b40') {
  parts.push(`<text x="${x}" y="${y}" text-anchor="${anchor}" font-size="${size}" font-weight="${bold}" fill="${color}">${s}</text>`);
}
function boundary(y,title,items,ty) {
  parts.push(`<path d="M32 ${y}H1068" stroke="#162b40" stroke-width="4"/>`);
  text(32,ty,title,26,'start',700);
  text(1068,ty,items,22,'end');
}
boundary(65,'Physical systems','Equipment · Sensors · Instrumentation',44);
boundary(319,'Engineering applications','Diagnosis · Forecasting · Optimization',362);
const w=x.bandwidth();
for (const [i,[title,a,b]] of stages.entries()) {
  const start=x(title), c=start+w/2;
  parts.push(`<rect x="${start}" y="119" width="${w}" height="146" rx="8" fill="${['#eaf3fa','#f0edff','#e4f6f3'][i]}"/>`);
  text(c,160,title,25,'middle',700,['#135ea1','#5738bc','#096961'][i]);
  text(c,202,a); text(c,233,b);
  if(i<2) parts.push(`<path d="M${start+w+4} 192h25m-8 -7 8 7-8 7" fill="none" stroke="#526578" stroke-width="3"/>`);
}
for(const [cx,y] of [[x(stages[0][0])+w/2,65],[x(stages[1][0])+w/2,65],[x(stages[2][0])+w/2,265]]) {
  parts.push(`<path d="M${cx} ${y}v47m-7 -8 7 8 7-8" stroke="#526578" stroke-width="3" fill="none"/>`);
}
parts.push('</svg>');
writeFileSync(new URL('../assets/engineering/architecture.svg',import.meta.url),parts.join('\n'));
