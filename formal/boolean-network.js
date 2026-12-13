'use strict';

/**
 * Finite-state Boolean network research tool.
 *
 * Internal state X = (J, Y, T) in {0,1}^3, external conditions (R, M, H).
 * Synchronous update. Two competing theories:
 *
 *   Theory A ("nature transformation"):  Y' = M AND (J XOR H)
 *   Theory B ("authority override"):     Y' = M AND (J OR  H)
 *
 * Both share:  J' = NOT (R OR Y),  T' = NOT J AND (Y OR H)
 *
 * T never feeds back: it is a slaved output variable (see Lemma 1).
 */

const VARIABLE_NAMES = Object.freeze(['J', 'Y', 'T']);
const PARAMETER_NAMES = Object.freeze(['R', 'M', 'H']);

function isPlainObject(value) {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}

function assertBinary(value, label) {
  if (value !== 0 && value !== 1) {
    throw new TypeError(`${label} must be 0 or 1; received ${String(value)}`);
  }
}

function validateParameters(parameters) {
  if (!isPlainObject(parameters)) {
    throw new TypeError('parameters must be a plain object with keys R, M, H');
  }
  const keys = Object.keys(parameters);
  if (
    keys.length !== PARAMETER_NAMES.length ||
    !PARAMETER_NAMES.every((name) => Object.prototype.hasOwnProperty.call(parameters, name))
  ) {
    throw new TypeError('parameters must contain exactly the keys R, M, H');
  }
  for (const name of PARAMETER_NAMES) assertBinary(parameters[name], `parameters.${name}`);
  return Object.freeze({ R: parameters.R, M: parameters.M, H: parameters.H });
}

function validateState(state, label = 'state') {
  if (!Array.isArray(state) || state.length !== 3) {
    throw new TypeError(`${label} must be an array [J, Y, T] of length 3`);
  }
  for (let i = 0; i < 3; i += 1) assertBinary(state[i], `${label}[${i}]`);
  return Object.freeze(state.slice());
}

function normalizeIntervention(intervention) {
  if (intervention === null || intervention === undefined) return null;
  if (!isPlainObject(intervention)) {
    throw new TypeError('intervention must be a plain object such as { J: 0 }');
  }
  const keys = Object.keys(intervention);
  if (keys.length === 0) throw new TypeError('intervention must pin at least one variable');
  const copy = {};
  for (const key of keys) {
    if (!VARIABLE_NAMES.includes(key)) {
      throw new TypeError(`unknown intervention target: ${key}`);
    }
    assertBinary(intervention[key], `intervention.${key}`);
    copy[key] = intervention[key];
  }
  return Object.freeze(copy);
}

const THEORIES = Object.freeze({
  A: Object.freeze({
    id: 'A',
    label: 'Theory A: Y\' = M AND (J XOR H)',
    nextY: (J, H) => J ^ H,
  }),
  B: Object.freeze({
    id: 'B',
    label: 'Theory B: Y\' = M AND (J OR H)',
    nextY: (J, H) => J | H,
  }),
});

function resolveTheory(theory) {
  if (typeof theory === 'string' && THEORIES[theory]) return THEORIES[theory];
  if (isPlainObject(theory) && typeof theory.id === 'string' && THEORIES[theory.id]) {
    return THEORIES[theory.id];
  }
  throw new TypeError("theory must be 'A', 'B', or a known theory object");
}

const ALL_STATES = Object.freeze(
  [0, 1].flatMap((J) => [0, 1].flatMap((Y) => [0, 1].map((T) => Object.freeze([J, Y, T]))))
);

function pinStep(intervention, state) {
  const copy = state.slice();
  for (const key of Object.keys(intervention)) {
    copy[VARIABLE_NAMES.indexOf(key)] = intervention[key];
  }
  return Object.freeze(copy);
}

function stepRaw(theory, state, parameters, intervention) {
  const J = state[0];
  const Y = state[1];
  const { R, M, H } = parameters;
  const next = [
    R === 0 && Y === 0 ? 1 : 0,
    M === 1 && theory.nextY(J, H) === 1 ? 1 : 0,
    J === 0 && (Y === 1 || H === 1) ? 1 : 0,
  ];
  return intervention ? pinStep(intervention, next) : Object.freeze(next);
}

/** Single validated step. Never mutates its arguments. */
function step(theory, state, parameters, intervention) {
  const t = resolveTheory(theory);
  const p = validateParameters(parameters);
  const s = validateState(state);
  const iv = normalizeIntervention(intervention);
  return stepRaw(t, s, p, iv);
}

/**
 * Enumerate fixed points. With an intervention, the pinned variables are
 * forced both in the candidate state and in every update.
 */
function findFixedPoints(theory, parameters, options = {}) {
  if (!isPlainObject(options)) throw new TypeError('options must be a plain object');
  const t = resolveTheory(theory);
  const p = validateParameters(parameters);
  const iv = normalizeIntervention(options.intervention ?? null);
  const result = [];
  const seen = new Set();
  for (const candidate of ALL_STATES) {
    const start = iv ? pinStep(iv, candidate) : candidate;
    const next = stepRaw(t, start, p, iv);
    if (next[0] === start[0] && next[1] === start[1] && next[2] === start[2]) {
      const key = start.join(',');
      if (!seen.has(key)) {
        seen.add(key);
        result.push(start);
      }
    }
  }
  return Object.freeze(result);
}

/**
 * Compute the trajectory from one initial state.
 * Detects the first repeated state; `transientLength` counts states before
 * the cycle, `cycleLength` is the exact period (1 => fixed point).
 * With an intervention, the initial state is pinned before the first step.
 */
function trajectory(theory, parameters, initialState, options = {}) {
  if (!isPlainObject(options)) throw new TypeError('options must be a plain object');
  const { intervention = null, maxSteps = 64 } = options;
  if (!Number.isInteger(maxSteps) || maxSteps < 1) {
    throw new TypeError('options.maxSteps must be a positive integer');
  }
  const t = resolveTheory(theory);
  const p = validateParameters(parameters);
  const iv = normalizeIntervention(intervention);

  let current = validateState(initialState, 'initialState');
  if (iv) current = pinStep(iv, current);

  const seen = new Map();
  const states = [];
  for (let index = 0; index <= maxSteps; index += 1) {
    const key = current.join(',');
    if (seen.has(key)) {
      const cycleStart = seen.get(key);
      const cycle = states.slice(cycleStart);
      return Object.freeze({
        states: Object.freeze(states),
        transientLength: cycleStart,
        cycleStart,
        cycleLength: cycle.length,
        period: cycle.length,
        cycle: Object.freeze(cycle),
        reachedLimit: false,
      });
    }
    seen.set(key, index);
    states.push(current);
    current = stepRaw(t, current, p, iv);
  }
  return Object.freeze({
    states: Object.freeze(states),
    transientLength: null,
    cycleStart: null,
    cycleLength: null,
    period: null,
    cycle: null,
    reachedLimit: true,
  });
}

function canonicalCycleKey(cycle) {
  const parts = cycle.map((state) => state.join(''));
  let best = null;
  for (let shift = 0; shift < parts.length; shift += 1) {
    const rotated = [];
    for (let k = 0; k < parts.length; k += 1) rotated.push(parts[(shift + k) % parts.length]);
    const key = rotated.join('|');
    if (best === null || key < best) best = key;
  }
  return best;
}

/**
 * Enumerate all 8 initial states and group them by attractor.
 * Each cycle is canonicalised (rotated to its lexicographically smallest
 * representation), so distinct phase offsets of one cycle are one attractor.
 */
function classifyAttractors(theory, parameters, options = {}) {
  if (!isPlainObject(options)) throw new TypeError('options must be a plain object');
  const t = resolveTheory(theory);
  const p = validateParameters(parameters);
  const iv = normalizeIntervention(options.intervention ?? null);

  const groups = new Map();
  for (const initialState of ALL_STATES) {
    const run = trajectory(t, p, initialState, { intervention: iv, maxSteps: ALL_STATES.length + 1 });
    if (run.reachedLimit) throw new Error('internal error: cycle detection failed');
    const key = canonicalCycleKey(run.cycle);
    if (!groups.has(key)) {
      groups.set(key, {
        key,
        type: run.cycleLength === 1 ? 'fixed-point' : 'cycle',
        period: run.cycleLength,
        cycle: run.cycle,
        members: [],
      });
    }
    groups.get(key).members.push({
      state: initialState,
      transientLength: run.transientLength,
    });
  }
  return groups;
}

/** Deterministic, comparable summary of the attractor landscape. */
function attractorSignature(theory, parameters, options = {}) {
  const groups = classifyAttractors(theory, parameters, options);
  const entries = [...groups.values()].map((group) =>
    Object.freeze({
      type: group.type,
      period: group.period,
      basinSize: group.members.length,
      canonical: group.key,
    })
  );
  entries.sort((a, b) => (a.canonical < b.canonical ? -1 : a.canonical > b.canonical ? 1 : 0));
  return Object.freeze(entries);
}

module.exports = Object.freeze({
  VARIABLE_NAMES,
  PARAMETER_NAMES,
  THEORIES,
  ALL_STATES,
  validateParameters,
  validateState,
  normalizeIntervention,
  step,
  findFixedPoints,
  trajectory,
  classifyAttractors,
  attractorSignature,
  canonicalCycleKey,
});
