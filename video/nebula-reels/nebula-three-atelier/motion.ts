import { Easing } from 'remotion';
export type Ease = (x: number) => number;
export const IO = Easing.bezier(0.6, 0, 0.15, 1), OUT = Easing.bezier(0.16, 1, 0.3, 1), IN = Easing.bezier(0.6, 0, 0.9, 0.4), SOFT = Easing.bezier(0.45, 0, 0.4, 1);
export const clamp = (x: number, a = 0, b = 1) => (x < a ? a : x > b ? b : x);
export const mix = (a: number, b: number, k: number) => a + (b - a) * k;
export const smooth = (x: number, a: number, b: number) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); };
/** 0 before a, 1 after b, with an ease between them. */
export const V = (t: number, a: number, b: number, e: Ease = IO) => e(clamp((t - a) / (b - a)));
/** Seen from a to b: in and out softly. */
export const during = (t: number, a: number, b: number, i = 0.35, o = 0.3) => smooth(t, a, a + i) * (1 - smooth(t, b - o, b));
/** Holds the first value and moves to each next one between its two times: [start, end, value]. */
export const keys = (t: number, first: number, moves: [number, number, number][], e: Ease = IO) => { let v = first; for (const [a, b, to] of moves) { if (t <= a) break; v = mix(v, to, V(t, a, b, e)); } return v; };
/** Lands with a small overshoot. */
export const land = (t: number, w = 11, z = 0.72) => { if (t <= 0) return 0; const d = w * Math.sqrt(1 - z * z); return 1 - Math.exp(-z * w * t) * (Math.cos(d * t) + ((z * w) / d) * Math.sin(d * t)); };
