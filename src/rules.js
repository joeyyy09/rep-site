// The app's progression rules (domain/Rules.kt, Progression.next) for a weighted exercise, ported line by line.
export const fmt = kg => String(+kg.toFixed(2));
const floorTo = (kg, step) => step <= 0 ? kg : Math.max(0, Math.floor(kg / step + 1e-9) * step);
/** sets: reps per set. rir: '4+', '2-3' or '0-1'. toughBefore: last session at this weight also fell short. */
export function next({ kg, step, lo, hi, sets, rir, toughBefore = false }) {
  const top = sets.every(r => r >= hi), below = sets.some(r => r < lo), w = fmt(kg);
  if (top && rir !== '0-1') {
    // A big jump first earns two extra reps. The app remembers that; here, already having them is the proof.
    if (kg > 0 && step > .1 * kg && !sets.every(r => r >= hi + 2)) return { kg, kind: 'stay', why: `Stay at ${w} kg: aim for ${hi + 2} reps before the jump to ${fmt(kg + step)}.` };
    return { kg: kg + step, kind: 'up', why: `Up ${fmt(step)} kg: ${hi} on every set with reps to spare.` };
  }
  if (below) {
    if (toughBefore) { const d = floorTo(kg * .9, step); return { kg: d, kind: 'down', why: `Two tough sessions: drop to ${fmt(d)} kg and rebuild.` }; }
    return { kg, kind: 'stay', why: `Stay at ${w} kg and beat last time by a rep.` };
  }
  if (top) return { kg, kind: 'stay', why: `Stay at ${w} kg: that was close to max, own it first.` };
  return { kg, kind: 'stay', why: `Stay at ${w} kg and beat last time by a rep.` };
}
