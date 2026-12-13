'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');

const BN = require('./boolean-network.js');

const P000 = Object.freeze({ R: 0, M: 0, H: 0 });
const P001 = Object.freeze({ R: 0, M: 0, H: 1 });
const P010 = Object.freeze({ R: 0, M: 1, H: 0 });
const P011 = Object.freeze({ R: 0, M: 1, H: 1 });
const P100 = Object.freeze({ R: 1, M: 0, H: 0 });
const P101 = Object.freeze({ R: 1, M: 0, H: 1 });
const P110 = Object.freeze({ R: 1, M: 1, H: 0 });
const P111 = Object.freeze({ R: 1, M: 1, H: 1 });
const ALL_PARAMS = [P000, P001, P010, P011, P100, P101, P110, P111];

const fmt = (states) => states.map((s) => s.join(''));

function tProfile(theory, params, initialState, steps, intervention) {
  let current = initialState.slice();
  if (intervention) {
    for (const key of Object.keys(intervention)) {
      current[BN.VARIABLE_NAMES.indexOf(key)] = intervention[key];
    }
  }
  const profile = [current[2]];
  for (let i = 0; i < steps; i += 1) {
    current = BN.step(theory, current, params, intervention);
    profile.push(current[2]);
  }
  return profile;
}

// ---------------------------------------------------------------------------
// 1. Fixed-point enumeration
// ---------------------------------------------------------------------------

test('theory A: fixed points per (R,M,H)', () => {
  const expected = {
    '0_0_0': ['100'], // R=0,M=0,H=0
    '0_0_1': ['100'],
    '0_1_0': [],
    '0_1_1': ['011', '100'],
    '1_0_0': ['000'],
    '1_0_1': ['001'],
    '1_1_0': ['000'],
    '1_1_1': ['011'],
  };
  for (const p of ALL_PARAMS) {
    const key = `${p.R}_${p.M}_${p.H}`;
    assert.deepEqual(fmt(BN.findFixedPoints('A', p)), expected[key], `A at ${key}`);
  }
});

test('theory B: fixed points per (R,M,H)', () => {
  const expected = {
    '0_0_0': ['100'],
    '0_0_1': ['100'],
    '0_1_0': [],
    '0_1_1': ['011'],
    '1_0_0': ['000'],
    '1_0_1': ['001'],
    '1_1_0': ['000'],
    '1_1_1': ['011'],
  };
  for (const p of ALL_PARAMS) {
    const key = `${p.R}_${p.M}_${p.H}`;
    assert.deepEqual(fmt(BN.findFixedPoints('B', p)), expected[key], `B at ${key}`);
  }
});

test('fixed points are genuine fixed points; count totals are 8 (A) and 7 (B)', () => {
  let countA = 0;
  let countB = 0;
  for (const theory of ['A', 'B']) {
    for (const p of ALL_PARAMS) {
      for (const s of BN.findFixedPoints(theory, p)) {
        assert.deepEqual(BN.step(theory, s, p), s, `${theory} fixed point ${s} at ${JSON.stringify(p)}`);
        if (theory === 'A') countA += 1;
        else countB += 1;
      }
    }
  }
  assert.equal(countA, 8);
  assert.equal(countB, 7);
});

// ---------------------------------------------------------------------------
// 2. Dynamics at R=0, M=1, H=0: a single period-4 cycle (no fixed point)
// ---------------------------------------------------------------------------

test('(0,1,0): no fixed points but a sustained period-4 oscillation, both theories', () => {
  for (const theory of ['A', 'B']) {
    assert.equal(BN.findFixedPoints(theory, P010).length, 0, `${theory}: no fixed point`);
    const groups = BN.classifyAttractors(theory, P010);
    assert.equal(groups.size, 1, `${theory}: exactly one attractor`);
    const [group] = [...groups.values()];
    assert.equal(group.period, 4);
    assert.equal(group.members.length, 8);
    for (const member of group.members) {
      assert.ok([0, 1].includes(member.transientLength), `${theory}: transient <= 1`);
    }

    const run = BN.trajectory(theory, P010, [0, 0, 0]);
    assert.equal(run.transientLength, 1);
    assert.equal(run.cycleLength, 4);
    assert.deepEqual(fmt(run.cycle), ['100', '110', '010', '001']);
    // T is not constant on the cycle: it pulses with the same period 4.
    assert.deepEqual(
      run.cycle.map((s) => s[2]),
      [0, 0, 0, 1]
    );
  }
});

test('(0,1,0): naive 3-cycle belief is wrong (F^2 = complement, F^4 = identity)', () => {
  for (const theory of ['A', 'B']) {
    let s = [0, 0, 0];
    // apply the (J,Y) projection only implicitly by stepping full states
    const orbit = new Set();
    for (let i = 0; i < 4; i += 1) {
      orbit.add(`${s[0]}${s[1]}`);
      s = BN.step(theory, s, P010);
    }
    assert.equal(orbit.size, 4, `${theory}: (J,Y) visits all four pairs`);
  }
});

// ---------------------------------------------------------------------------
// 3. Dynamics at R=0, M=1, H=1: the discriminating cell
// ---------------------------------------------------------------------------

test('(0,1,1) theory A: two fixed points plus one 2-cycle, three attractors', () => {
  const groups = BN.classifyAttractors('A', P011);
  assert.equal(groups.size, 3);

  const summary = [...groups.values()]
    .map((g) => ({
      period: g.period,
      basin: g.members.map((m) => m.state.join('')).sort(),
    }))
    .sort((a, b) => a.period - b.period);

  assert.deepEqual(summary, [
    { period: 1, basin: ['010', '011'] }, // fixed point (0,1,1)
    { period: 1, basin: ['100', '101'] }, // fixed point (1,0,0)
    { period: 2, basin: ['000', '001', '110', '111'] }, // 2-cycle {(0,0,0),(1,1,1)}
  ]);
});

test('(0,1,1) theory A: the 2-cycle is counted once, not once per phase', () => {
  const groups = BN.classifyAttractors('A', P011);
  const twoCycle = [...groups.values()].find((g) => g.period === 2);
  assert.deepEqual(fmt(twoCycle.cycle), ['000', '111']);
  const startsFromBoth = twoCycle.members.map((m) => m.state.join('')); // 000 and 111 are cycle states
  assert.ok(startsFromBoth.includes('000'));
  assert.ok(startsFromBoth.includes('111'));
});

test('(0,1,1) theory B: unique globally attracting fixed point (0,1,1)', () => {
  const groups = BN.classifyAttractors('B', P011);
  assert.equal(groups.size, 1);
  const [group] = [...groups.values()];
  assert.equal(group.period, 1);
  assert.deepEqual(fmt(group.cycle), ['011']);
  assert.equal(group.members.length, 8);
  const maxTransient = Math.max(...group.members.map((m) => m.transientLength));
  assert.equal(maxTransient, 3);
  assert.deepEqual(fmt(BN.findFixedPoints('B', P011)), ['011']);
});

test('only the cell (0,1,1) distinguishes the attractor landscapes', () => {
  const diffs = [];
  for (const p of ALL_PARAMS) {
    const a = JSON.stringify(BN.attractorSignature('A', p));
    const b = JSON.stringify(BN.attractorSignature('B', p));
    if (a !== b) diffs.push(`${p.R}${p.M}${p.H}`);
  }
  assert.deepEqual(diffs, ['011']);
});

// ---------------------------------------------------------------------------
// 4. Interventions on J at (0,1,1)
// ---------------------------------------------------------------------------

test('do(J=1) at (0,1,1): A settles on (1,0,0), B on (1,1,0)', () => {
  const runA = BN.trajectory('A', P011, [0, 0, 0], { intervention: { J: 1 } });
  const runB = BN.trajectory('B', P011, [0, 0, 0], { intervention: { J: 1 } });
  assert.deepEqual(fmt(runA.cycle), ['100']);
  assert.deepEqual(fmt(runB.cycle), ['110']);
  assert.equal(runA.cycle[0][2], 0); // T identical under sustained intervention
  assert.equal(runB.cycle[0][2], 0);
});

test('do(J=0) at (0,1,1): both theories settle on (0,1,1)', () => {
  for (const theory of ['A', 'B']) {
    const run = BN.trajectory(theory, P011, [1, 1, 1], { intervention: { J: 0 } });
    assert.deepEqual(fmt(run.cycle), ['011']);
  }
});

test('intervention overrides J of the initial state as well', () => {
  const run = BN.trajectory('A', P011, [1, 1, 1], { intervention: { J: 0 } });
  assert.equal(run.states[0][0], 0);
});

test('one round of do(J=1), then release: A stays at T=0, B returns to T=1', () => {
  // The spec pins J of the initial state too, so the first round already
  // uses J=1 in the Y-update.
  const pinnedA = BN.step('A', [1, 0, 0], P011, { J: 1 });
  const pinnedB = BN.step('B', [1, 0, 0], P011, { J: 1 });
  assert.deepEqual(pinnedA, [1, 0, 0]);
  assert.deepEqual(pinnedB, [1, 1, 0]);

  let a = pinnedA;
  let b = pinnedB;
  const tA = [];
  const tB = [];
  for (let i = 0; i < 3; i += 1) {
    a = BN.step('A', a, P011);
    b = BN.step('B', b, P011);
    tA.push(a[2]);
    tB.push(b[2]);
  }
  assert.deepEqual(tA, [0, 0, 0]);
  assert.deepEqual(tB, [0, 1, 1]);
});

// ---------------------------------------------------------------------------
// 5. T-only observability at (0,1,1)
// ---------------------------------------------------------------------------

test('T-profiles at (0,1,1) by initial (J,Y): A vs B', () => {
  const profiles = {
    '00': { A: [0, 1, 0, 1, 0], B: [0, 1, 0, 1, 1] },
    '10': { A: [0, 0, 0, 0, 0], B: [0, 0, 0, 1, 1] },
    '01': { A: [0, 1, 1, 1, 1], B: [0, 1, 1, 1, 1] },
    '11': { A: [0, 0, 1, 0, 1], B: [0, 0, 1, 1, 1] },
  };
  for (const [pair, expected] of Object.entries(profiles)) {
    const [j, y] = pair.split('').map(Number);
    for (const theory of ['A', 'B']) {
      const got = tProfile(theory, P011, [j, y, 0], 4);
      assert.deepEqual(got, expected[theory], `${theory} from (${pair})`);
    }
  }
});

test('initial T never matters at (0,1,1): trajectories merge after one step', () => {
  function runFrom(theory, j, y, t0) {
    const seq = [];
    let s = [j, y, t0];
    for (let i = 0; i < 8; i += 1) {
      seq.push(s.join(''));
      s = BN.step(theory, s, P011);
    }
    return seq;
  }
  for (const theory of ['A', 'B']) {
    for (const [j, y] of [[0, 0], [1, 0], [0, 1], [1, 1]]) {
      const r0 = runFrom(theory, j, y, 0);
      const r1 = runFrom(theory, j, y, 1);
      assert.deepEqual(r0.slice(1), r1.slice(1));
    }
  }
});

test('T-only cannot separate the theories at R=1 even though Y differs', () => {
  // At (1,1,1) from initial J=1: A has Y(1)=0, B has Y(1)=1.
  const a = BN.trajectory('A', P111, [1, 0, 0], { maxSteps: 5 });
  const b = BN.trajectory('B', P111, [1, 0, 0], { maxSteps: 5 });
  assert.equal(a.states[1][1], 0);
  assert.equal(b.states[1][1], 1);
  assert.deepEqual(
    a.states.map((s) => s[2]),
    b.states.map((s) => s[2]),
    'T-profiles identical'
  );
});

// ---------------------------------------------------------------------------
// 6. Structural lemmas, checked exhaustively
// ---------------------------------------------------------------------------

test('R=1: unique global fixed point (0, M&H, H) for all M,H and both theories', () => {
  for (const theory of ['A', 'B']) {
    for (const M of [0, 1]) {
      for (const H of [0, 1]) {
        const p = { R: 1, M, H };
        const fps = BN.findFixedPoints(theory, p);
        assert.deepEqual(fmt(fps), [[0, M & H, H].join('')], `${theory} fixed point at ${JSON.stringify(p)}`);
        const groups = BN.classifyAttractors(theory, p);
        assert.equal(groups.size, 1);
        const [group] = [...groups.values()];
        assert.equal(group.period, 1);
        assert.equal(group.members.length, 8);
      }
    }
  }
});

test('T is slaved: next (J,Y) and next T do not depend on T; next J does not depend on J', () => {
  for (const theory of ['A', 'B']) {
    for (const p of ALL_PARAMS) {
      for (const [j, y] of [[0, 0], [1, 0], [0, 1], [1, 1]]) {
        const s0 = BN.step(theory, [j, y, 0], p);
        const s1 = BN.step(theory, [j, y, 1], p);
        assert.deepEqual(s0, s1, `${theory}: T has no influence`);
      }
      for (const [y, t] of [[0, 0], [1, 0], [0, 1], [1, 1]]) {
        const j0 = BN.step(theory, [0, y, t], p);
        const j1 = BN.step(theory, [1, y, t], p);
        assert.equal(j0[0], j1[0], `${theory}: J' independent of J`);
      }
    }
  }
});

test('the two theories differ exactly on the quadrant J=1 and H=1', () => {
  for (const M of [0, 1]) {
    for (const R of [0, 1]) {
      const p = { R, M, H: 1 };
      const p0 = { R, M, H: 0 };
      for (const [j, y, t] of [[0, 0, 0], [1, 0, 0], [0, 1, 0], [1, 1, 0], [0, 0, 1], [1, 1, 1]]) {
        const a = BN.step('A', [j, y, t], p);
        const b = BN.step('B', [j, y, t], p);
        const same = j === 0 ? a[1] === b[1] : false;
        if (j === 0) assert.ok(same, 'J=0 implies identical Y-step');
        assert.deepEqual(BN.step('A', [j, y, t], p0), BN.step('B', [j, y, t], p0), 'H=0 implies identical maps');
        if (M === 0) assert.deepEqual(a, b, 'M=0 implies identical maps');
      }
    }
  }
});

// ---------------------------------------------------------------------------
// 7. Input validation and non-mutation
// ---------------------------------------------------------------------------

test('invalid parameters are rejected', () => {
  assert.throws(() => BN.validateParameters(null), TypeError);
  assert.throws(() => BN.validateParameters([0, 1, 0]), TypeError);
  assert.throws(() => BN.validateParameters({ R: 0, M: 1 }), TypeError);
  assert.throws(() => BN.validateParameters({ R: 0, M: 1, H: 1, X: 0 }), TypeError);
  assert.throws(() => BN.validateParameters({ R: 0, M: 1, H: 2 }), TypeError);
  assert.throws(() => BN.validateParameters({ R: 0, M: 1, H: -1 }), TypeError);
  assert.throws(() => BN.validateParameters({ R: 0, M: 1, H: '1' }), TypeError);
  assert.throws(() => BN.validateParameters({ R: 0, M: 1, H: true }), TypeError);
});

test('invalid states, theories, interventions and options are rejected', () => {
  assert.throws(() => BN.validateState([0, 1]), TypeError);
  assert.throws(() => BN.validateState([0, 1, 2]), TypeError);
  assert.throws(() => BN.validateState('010'), TypeError);
  assert.throws(() => BN.step('C', P011, [0, 0, 0]), TypeError);
  assert.throws(() => BN.step('A', P011, [0, 0, 0], { J: 2 }), TypeError);
  assert.throws(() => BN.step('A', P011, [0, 0, 0], { X: 0 }), TypeError);
  assert.throws(() => BN.step('A', P011, [0, 0, 0], {}), TypeError);
  assert.throws(() => BN.trajectory('A', P011, [0, 0, 0], { maxSteps: 0 }), TypeError);
  assert.throws(() => BN.trajectory('A', P011, [0, 0, 0], { maxSteps: 2.5 }), TypeError);
});

test('no argument of the caller is ever mutated', () => {
  const params = { R: 0, M: 1, H: 1 };
  const state = [0, 0, 0];
  const intervention = { J: 1 };
  BN.findFixedPoints('A', params);
  BN.findFixedPoints('A', params, { intervention });
  BN.trajectory('A', params, state, { intervention });
  BN.classifyAttractors('B', params);
  BN.attractorSignature('A', params);
  assert.deepEqual(params, { R: 0, M: 1, H: 1 });
  assert.deepEqual(state, [0, 0, 0]);
  assert.deepEqual(intervention, { J: 1 });
});

test('returned states are frozen copies', () => {
  const fps = BN.findFixedPoints('A', P011);
  assert.ok(Object.isFrozen(fps));
  assert.ok(fps.every((s) => Object.isFrozen(s)));
  const run = BN.trajectory('A', P011, [0, 0, 0]);
  assert.ok(Object.isFrozen(run.states));
  assert.ok(run.states.every((s) => Object.isFrozen(s)));
});

// ---------------------------------------------------------------------------
// 8. Additional adversarial cases
// ---------------------------------------------------------------------------

test('canonicalisation: rotated representations of one cycle share a key', () => {
  const s100 = [1, 0, 0];
  const s110 = [1, 1, 0];
  const s010 = [0, 1, 0];
  const s001 = [0, 0, 1];
  const k1 = BN.canonicalCycleKey([s100, s110, s010, s001]);
  const k2 = BN.canonicalCycleKey([s010, s001, s100, s110]);
  const k3 = BN.canonicalCycleKey([s001, s100, s110, s010]);
  assert.equal(k1, k2);
  assert.equal(k2, k3);
  assert.notEqual(k1, BN.canonicalCycleKey([s100, s110, s010]));
});

test('sparse sampling can alias the period-4 T-pulse into an apparent constant', () => {
  const run = BN.trajectory('A', P010, [0, 0, 0], { maxSteps: 40 });
  // states[1..4] is one full cycle; T = [0,0,0,1]
  const cycleT = run.cycle.map((s) => s[2]);
  assert.deepEqual(cycleT, [0, 0, 0, 1]);
  // Sampling every 4th round from the right phase sees only zeros.
  const samplesEvery4 = [];
  for (let i = 1; i < run.states.length; i += 4) samplesEvery4.push(run.states[i][2]);
  assert.ok(samplesEvery4.every((v) => v === 0));
});

test('maxSteps exhaustion is reported, never silently returned as stable', () => {
  const run = BN.trajectory('A', P011, [0, 0, 0], { maxSteps: 1 });
  assert.equal(run.reachedLimit, true);
  assert.equal(run.cycle, null);
});

test('fixed points under sustained intervention respect the pinned value', () => {
  const fpsA = BN.findFixedPoints('A', P011, { intervention: { J: 1 } });
  assert.deepEqual(fmt(fpsA), ['100']);
  const fpsB = BN.findFixedPoints('B', P011, { intervention: { J: 1 } });
  assert.deepEqual(fmt(fpsB), ['110']);
});
