'use strict';

const BN = require('./boolean-network.js');

const PARAMS = [];
for (const R of [0, 1]) for (const M of [0, 1]) for (const H of [0, 1]) PARAMS.push({ R, M, H });

const fmt = (states) => states.map((s) => `(${s.join(',')})`).join(' ') || '\\emptyset';
const cell = (p) => `(${p.R},${p.M},${p.H})`;

function summary(theory, p) {
  const groups = BN.classifyAttractors(theory, p);
  return [...groups.values()]
    .map((g) => {
      const kind = g.period === 1 ? 'FP' : `cyclic(${g.period})`;
      const cycle = g.cycle.map((s) => s.join('')).join('->');
      const maxTransient = Math.max(...g.members.map((m) => m.transientLength));
      return `${kind} {${cycle}} basin=${g.members.length} maxTransient=${maxTransient}`;
    })
    .join(' ; ');
}

console.log('## Fixed points per parameter cell\n');
console.log('| (R,M,H) | Theory A | Theory B |');
console.log('|---|---|---|');
for (const p of PARAMS) {
  console.log(`| ${cell(p)} | ${fmt(BN.findFixedPoints('A', p))} | ${fmt(BN.findFixedPoints('B', p))} |`);
}

console.log('\n## Attractor landscapes (full 8-state space)\n');
console.log('| (R,M,H) | Theory A | Theory B |');
console.log('|---|---|---|');
for (const p of PARAMS) {
  console.log(`| ${cell(p)} | ${summary('A', p)} | ${summary('B', p)} |`);
}

console.log('\n## Trajectories at (0,1,0) [theories identical]\n');
for (const init of BN.ALL_STATES) {
  const run = BN.trajectory('A', { R: 0, M: 1, H: 0 }, init);
  const seq = run.states.map((s) => s.join('')).join(' -> ');
  console.log(`- ${init.join('')}: ${seq} (transient ${run.transientLength}, period ${run.cycleLength})`);
}

console.log('\n## Trajectories at (0,1,1)\n');
for (const init of BN.ALL_STATES) {
  const a = BN.trajectory('A', { R: 0, M: 1, H: 1 }, init);
  const b = BN.trajectory('B', { R: 0, M: 1, H: 1 }, init);
  console.log(
    `- ${init.join('')}: A ${a.states.map((s) => s.join('')).join(' -> ')} (tr ${a.transientLength}, per ${a.cycleLength})` +
      ` | B ${b.states.map((s) => s.join('')).join(' -> ')} (tr ${b.transientLength}, per ${b.cycleLength})`
  );
}

console.log('\n## T-profiles at (0,1,1) by initial (J,Y), rounds t=0..5\n');
console.log('| init (J,Y) | A: T(0..5) | B: T(0..5) |');
console.log('|---|---|---|');
function steps(theory, init, count) {
  const seq = [];
  let s = init;
  for (let i = 0; i < count; i += 1) {
    seq.push(s.join(''));
    s = BN.step(theory, s, { R: 0, M: 1, H: 1 });
  }
  return seq;
}for (const [j, y] of [[0, 0], [1, 0], [0, 1], [1, 1]]) {
  const a = steps('A', [j, y, 0], 6).map((s) => s[2]);
  const b = steps('B', [j, y, 0], 6).map((s) => s[2]);
  console.log(`| ${j}${y} | ${a.join(',')} | ${b.join(',')} |`);
}

console.log('\n## Attractor signature equality across cells\n');
for (const p of PARAMS) {
  const a = JSON.stringify(BN.attractorSignature('A', p));
  const b = JSON.stringify(BN.attractorSignature('B', p));
  console.log(`- ${cell(p)}: ${a === b ? 'identical' : 'DIFFERENT'}`);
}

console.log('\n## Intervention sweep at (0,1,1)\n');
for (const pin of [0, 1]) {
  for (const theory of ['A', 'B']) {
    const groups = BN.classifyAttractors(theory, { R: 0, M: 1, H: 1 }, { intervention: { J: pin } });
    const desc = [...groups.values()]
      .map((g) => `${g.period === 1 ? 'FP' : `cyclic(${g.period})`} {${g.cycle.map((s) => s.join('')).join('->')}} basin=${g.members.length}`)
      .join(' ; ');
    console.log(`- do(J=${pin}) theory ${theory}: ${desc}`);
  }
}
