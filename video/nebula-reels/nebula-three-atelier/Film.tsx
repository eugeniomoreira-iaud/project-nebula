// One cloud, one camera: every scene changes the same points. Times are seconds from the start of the video.
import React from 'react';
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from 'remotion';
import { draw, H, project, W } from './cloud';
import type { Cam, Cloud, Look } from './cloud';
import { C, rgb } from './theme';
import type { RGB } from './theme';
import { Ground, Paint, useAssets } from './parts';
import type { Assets } from './parts';
import { clamp, during, IN, IO, keys, land, mix, OUT, smooth, SOFT, V } from './motion';

export const LENGTH = 4098; // frames, 136.6 s
/** The camera flight lasts HOLD seconds longer than in the other scenes' clock, which waits at REST. real: seconds of the video. */
const REST = 99.45, HOLD = 4;
/** After the list of functions the clock jumps over SKIP seconds, where a screen recording was planned. */
const LISTED = 105.3, SKIP = 6.3;
const clock = (real: number) => { const t = Math.min(real, Math.max(REST, real - HOLD)); return t < LISTED - 1e-6 ? t : t + SKIP; };
const RAD = Math.PI / 180;
const LIGHT = rgb(C.cr), DARK = rgb(C.tt), TEAL = rgb(C.tq), APRICOT = rgb(C.da), BONE: RGB = [240, 235, 214], EDL = 5; // softer edges than without ambient occlusion
type V3 = [number, number, number];

// ---------------------------------------------------------------- camera
/** Turn and height in degrees, width of the scene at the target, field of view. */
type Pose = { tgt: V3; az: number; el: number; w: number; fov: number; dy: number };
const START: Pose = { tgt: [0, 4, 9.6], az: -111, el: 1.5, w: 31, fov: 31, dy: 210 };
const FRONT: Pose = { tgt: [0, 4, 9.6], az: -118, el: -0.6, w: 29.5, fov: 31, dy: 210 }, ANGLE: Pose = { tgt: [-1, 6, 9.6], az: -122, el: 1.5, w: 34.3, fov: 35, dy: 170 };
// moves between scenes are quick; inside a scene the camera only turns a little and comes to rest
const SHOTS: [number, number, Pose][] = [
  [0, 9, FRONT],
  [8.9, 11.4, { tgt: [0.9, 0, 8.3], az: -112, el: -19.8, w: 6, fov: 46, dy: 60 }],
  [12.4, 15, FRONT],
  [15, 17, ANGLE], [16.8, 22.5, { ...ANGLE, az: -119.4 }],
  [24, 25.9, { tgt: [0, 6, 9.8], az: -94.5, el: -2.5, w: 28.5, fov: 25, dy: 190 }],
  [31, 32.8, { tgt: [0, 10, 15], az: -122, el: 12, w: 50, fov: 35, dy: 280 }], [32.8, 35.9, { tgt: [0, 10, 15], az: -119, el: 12, w: 50, fov: 35, dy: 280 }],
  [36, 37.7, { tgt: [-12, -1, 44], az: -128, el: 27, w: 235, fov: 36, dy: 200 }], [37.7, 40.4, { tgt: [-12, -1, 44], az: -125, el: 27, w: 235, fov: 36, dy: 200 }],
  [40.3, 42.2, { tgt: [1, 13, 8], az: -127, el: 22, w: 58, fov: 36, dy: 130 }], [42.2, 44.5, { tgt: [1, 13, 8], az: -125, el: 22, w: 58, fov: 36, dy: 130 }],
  [44.6, 47, { tgt: [-6, 4, 2], az: -133, el: 34, w: 88, fov: 38, dy: 130 }],
  [51.6, 53.8, { tgt: [0, 14, 8], az: -122, el: 20, w: 52, fov: 34, dy: 180 }],
  [57, 60.6, { tgt: [0, 12, 8.6], az: -136, el: 14, w: 41, fov: 34, dy: 190 }],
  [61, 63.2, { tgt: [0, 13, 15], az: -127, el: 14, w: 64, fov: 36, dy: 170 }],
  [64.6, 66, { tgt: [0, 12, 8.6], az: -122, el: 14, w: 46, fov: 34, dy: 170 }],
  [67.7, 69, { tgt: [0, 12, 8], az: -108, el: 12, w: 42, fov: 32, dy: 150 }],
  [68.7, 70.9, { tgt: [0, 11.5, 7.2], az: -33, el: 13.7, w: 35.5, fov: 28, dy: 100 }],
  [73, 74.8, { tgt: [0, 7, 5], az: -133.3, el: 18.9, w: 47, fov: 34, dy: 170 }], [74.8, 77, { tgt: [0, 7, 5], az: -131, el: 18.9, w: 47, fov: 34, dy: 170 }],
  [77, 78.6, { tgt: [0, 4, 9.4], az: -118, el: -1.5, w: 29.5, fov: 31, dy: 230 }], [78.6, 81.4, { tgt: [0, 4, 9.4], az: -115.4, el: -1.5, w: 29.5, fov: 31, dy: 230 }],
  [81.5, 83.3, { tgt: [0, 0, 10.4], az: -90, el: 0, w: 27, fov: 3, dy: 110 }],
  [85.5, 87.3, { tgt: [0, 4, 9.4], az: -118, el: -1.5, w: 29.5, fov: 31, dy: 240 }],
  [94.4, 96.2, { tgt: [0, 5, 3], az: -129.5, el: 32, w: 84, fov: 36, dy: 190 }],
];
/** The drawn camera flight, s from 0 to 1. */
const flight = (s: number): V3 => { const a = (-168 + 190 * s) * RAD, r = 41 - 5 * s; return [r * Math.cos(a), 11 + r * Math.sin(a), 6 + 13 * s ** 1.3]; };
const FLY = (real: number) => 0.8 * V(real, 98.3, 104.4, SOFT);
function camera(t: number, real: number): Cam {
  const p = { ...START, tgt: [...START.tgt] as V3 };
  for (const [a, b, q] of SHOTS) {
    if (t <= a) break;
    const k = V(t, a, b, SOFT);
    for (const n of ['az', 'el', 'fov', 'dy'] as const) p[n] = mix(p[n], q[n], k);
    p.w = Math.exp(mix(Math.log(p.w), Math.log(q.w), k));
    p.tgt = p.tgt.map((v, i) => mix(v, q.tgt[i], k)) as V3;
  }
  const d = p.w / 2 / Math.tan((p.fov * RAD) / 2), ce = Math.cos(p.el * RAD);
  let eye: V3 = [p.tgt[0] + d * ce * Math.cos(p.az * RAD), p.tgt[1] + d * ce * Math.sin(p.az * RAD), p.tgt[2] + d * Math.sin(p.el * RAD)];
  let ref = p.w / 2 / Math.tan(17.5 * RAD);
  const f = V(real, 97.9, 99.4);
  if (f > 0) {
    const e = flight(FLY(real));
    eye = eye.map((v, i) => mix(v, e[i], f)) as V3; p.tgt = p.tgt.map((v, i) => mix(v, [0, 11, 8.5][i], f)) as V3;
    p.fov = mix(p.fov, 62, f); p.dy = mix(p.dy, 0, f); ref = mix(ref, 30, f);
  }
  return { eye, tgt: p.tgt, fov: p.fov, dy: p.dy, ref };
}

// ---------------------------------------------------------------- nodes of the real octree, computed by Nebula from this cloud
/** Root cube. The church lies in one node of level 2, whose nodes of level 4 start at HOME. */
const LO: V3 = [-76, -65, -2.9], SIDE = 128, HOME = [8, 8, 0];
const S1 = (t: number) => keys(t, 0, [[38.4, 39.3, 11], [40.4, 41.5, 0]]), S2 = (t: number) => keys(t, 0, [[39.5, 40.3, 5], [40.4, 41.5, 0]]);
const G1 = (t: number) => keys(t, 0, [[41.8, 42.7, 5.2], [44.6, 46, 1.6], [52, 53.6, 5.2], [56.2, 57.3, 0]]);
const G2 = (t: number) => keys(t, 0, [[42.9, 43.8, 2.6], [44.6, 46, 0.8], [52, 53.6, 2.6], [56.2, 57.3, 0]]);
const id = (x: number, y: number, z: number) => (x << 8) | (y << 4) | z;
const noise = (i: number) => { const s = Math.sin(i * 127.1 + 3.7) * 43758.5453; return s - Math.floor(s); };
/** The camera drawn in the scene: where it is and where it looks. */
const EYE: V3 = [-31, -27, 9], HALF = 24;
const look = (t: number) => keys(t, 4, [[46.4, 49, 78], [49.2, 51.6, 42]], SOFT);

// ---------------------------------------------------------------- the points
const DOOR: V3 = [0, 0, 2.2];
const BOX: [V3, V3] = [[-11, -1.2, -0.6], [0.5, 13, 8.2]];
/** How far the camera is into the façade, 0 to 1. */
const dive = (t: number) => V(t, 8.9, 11.4) * (1 - V(t, 12.4, 15));
/** Where the reduced cloud ends on the picture, from the left. */
const split = (t: number) => (W / 2) * (V(t, 25.9, 27.9) - V(t, 30.9, 32));
const cut = (t: number) => mix(11.5, -7, V(t, 69.9, 71.8, SOFT)) + 18.5 * V(t, 73, 74.3, SOFT); // it stops at 0.4; the rest is the near half leaving
const pale = (t: number) => V(t, 77, 78) - V(t, 82, 83.2);
/** 1 while the two surveys are apart. */
const apart = (t: number) => V(t, 62, 63.1, SOFT) * (1 - V(t, 64.7, 65.5, IO));
/** Fine alignment: the drone survey lands a little off and each iteration moves it: east, north, up, turn in degrees, part of the wrong scale left. The poses are illustrative; the end is Nebula's. */
const ITER = [65.8, 66.3, 66.8, 67.3], POSES = [[2.6, -2, 1.9, 9, 1], [-1.5, 1.3, 0.9, -5, 0.6], [0.9, -0.7, -0.5, 2.6, 0.3], [-0.4, 0.35, 0.2, -1.1, 0.1], [0, 0, 0, 0, 0]];
type Fit = { on: number; m: number[] };
function fitting(t: number): Fit {
  const m = POSES[0].map((v, i) => keys(t, v, ITER.map((s, n) => [s, s + 0.32, POSES[n + 1][i]] as [number, number, number])) * V(t, 62, 63.1, SOFT));
  return { on: apart(t), m };
}
/** Where a point of the drone or of the SLAM survey is before both fit. size: scale of the drone survey before Nebula's registration. */
function shift(p: { x: number; y: number; z: number }, drone: boolean, { on, m }: Fit, size: number) {
  if (!drone) { p.z -= 6 * on; return; }
  const a = (m[3] - 16 * on) * RAD, s = mix(1, size, m[4]), x = p.x * s, y = (p.y - 14) * s;
  p.x = x * Math.cos(a) - y * Math.sin(a) + m[0]; p.y = 14 + x * Math.sin(a) + y * Math.cos(a) + m[1]; p.z = p.z * s + 20 * on + m[2];
}

/** Blocks of the octree copied from the disk to the four places of the memory: block, and the place it takes. */
const TRIPS: [number, number, number][] = [[8, 8, 0], [9, 8, 0], [10, 8, 0], [9, 8, 1], [8, 8, 1], [8, 8, 2], [8, 9, 0], [8, 10, 0]];
const PLACE = (n: number): V3 => [-8.6 + 8.6 * (n & 1), 2 + 8.6 * ((n >> 1) & 1), 27];
const MEMORY: [V3, V3] = [[-9.2, 1.4, 26.4], [9.2, 19.2, 35.6]];
const TRIP = (t: number, n: number) => { const a = 32.9 + 0.26 * n, b = Math.min(a + 1.1, 35.3); return V(t, a, a + 0.6) * (1 - V(t, b, b + 0.55)); };
const copies = (t: number): Look => ({ scene: 'copies', size: 0.034, edl: EDL, min: 1.1, moves: TRIPS.flatMap(([a, b, e], n) => { const k = TRIP(t, n), q = PLACE(n), at = [a, b, e].map((v, i) => LO[i] + 8 * v); return k < 0.01 ? [] : [{ id: id(a, b, e), d: q.map((v, i) => (v - at[i]) * k) }]; }) });
/** What the points do at t; the shader in cloud.ts does it to each one. */
function points(t: number, real: number, cloud: Cloud, few = false): Look {
  const soil = keys(t, 1, [[9.4, 10.5, 0], [24.1, 25.3, 1], [31, 31.9, 0], [36, 37, 1], [40.7, 41.7, 0], [45, 46.2, 1], [52, 53, 0], [74.4, 75.1, 1], [77, 77.8, 0], [86, 87, 1]]);
  if (few) return { scene: 'few', size: 0.085, edl: 0, ao: 0, min: 1, n: Math.round(cloud.n * 0.0095), set: { soil } };
  // "A nuvem pode ser maior que a memória": the whole church stays on the disk, dimmed, while copies() moves its blocks
  if (t >= 31 && t < 36) return { scene: 'idea', size: 0.032, edl: EDL, min: 1.1, max: 40, set: { soil, ghost: V(t, 32.4, 33.1) * (1 - V(t, 35.3, 36)) } };
  if (t < 36) {
    const e = 1 - dive(t);
    return { scene: 'opening', size: mix(0.012, 0.032, e), edl: EDL * smooth(e, 0.1, 0.6), ao: V(t, 2, 6.5) * smooth(e, 0.3, 0.95), min: 1.1, max: t < 6.8 ? 4.4 : 40, set: { T: t, soil, part: 0.3 + 0.7 * V(t, 3.2, 6.2), e, all: smooth(e, 0.55, 0.95),
      behind: e < 0.8 ? 0.45 + 40 * smooth(e, 0.3, 0.8) : 99, out_: 26 * V(t, 17.8, 21, SOFT), stay: 1 - smooth(t, 24, 24.8) } };
  }
  if (t < 58) {
    const yaw = look(t), nodes = new Float32Array(16384);
    for (let a = 0; a < 16; a++) for (let b = 0; b < 16; b++) for (let e = 0; e < 16; e++) {
      const x = LO[0] + a * 8 + 4 - EYE[0], y = LO[1] + b * 8 + 4 - EYE[1], n = id(a, b, e), d = Math.hypot(x, y);
      let g = Math.atan2(y, x) / RAD - yaw; g = Math.abs(((g + 540) % 360) - 180);
      nodes[4 * n] = (1 - smooth(g, HALF - 1, HALF + 8)) * (1 - smooth(t, 51.4, 52.2)); nodes[4 * n + 1] = d < 24 ? 7 : d < 48 ? 6 : 5; // as Nebula does: a node loads while its spacing, which halves per level, is wide enough on the screen
      nodes[4 * n + 2] = 1.05 * V(t, 53.2, 55 + 1.1 * noise(n), SOFT);
    }
    return { scene: 'octree', size: 0.034, edl: EDL, ao: 1 - 0.6 * V(t, 45.2, 46.3) * (1 - V(t, 51.4, 52.2)), min: 1.1, nodes, set: { T: t, soil, dim: V(t, 45.2, 46.3), s1: S1(t), s2: S2(t), g1: G1(t), g2: G2(t) } };
  }
  if (t < 69) {
    // the two real surveys: the photographs of the drone and the SLAM scan, each complete
    const two = V(t, 61.2, 62) * (1 - V(t, 68, 68.7)), { on, m } = fitting(t);
    return { scene: 'surveys', size: 0.034, edl: EDL, ao: 1 - 0.6 * two, min: 1.1, n: two > 0 ? cloud.all : cloud.n, set: { two, on, mx: m[0], my: m[1], mz: m[2], turn: (m[3] - 16 * on) * RAD, scale: mix(1, 1 / cloud.scale, m[4]) } };
  }
  if (t < 85.6) return { scene: 'tools', size: 0.034, edl: EDL, min: 1.1, set: { soil, leave: cut(t), cutting: t > 69.85 && t < 74.35 ? 1 : 0, pale: pale(t), grow: land(t - 78.6, 6, 0.6) * (1 - V(t, 82, 83)),
    paint: V(t, 74, 74.7) * (1 - V(t, 78, 78.1)), plant: V(t, 75.1, 75.7) * (1 - V(t, 77, 77.8)) } };
  const k = V(t, 86, 89.6, SOFT), day = V(t, 85.8, 87);
  return { scene: 'day', size: keys(real, 0.034, [[97.9, 99.4, 0.045]]), edl: mix(EDL, EDL * 0.7, day), min: 1.1, sun: [mix(-80, -134, k), mix(20, 41, k)], set: { soil, day, wide: V(t, 94.5, 95.5), low: mix(1.7, 2.4, V(real, 97.9, 99.4)) } };
}

// ---------------------------------------------------------------- lines over the points
type Ctx = CanvasRenderingContext2D;
const seg = (x: Ctx, a: number[], b: number[], k = 1) => { if (k <= 0) return; x.beginPath(); x.moveTo(a[0], a[1]); x.lineTo(mix(a[0], b[0], k), mix(a[1], b[1], k)); x.stroke(); };
const dot = (x: Ctx, p: number[], r: number) => { if (r <= 0) return; x.beginPath(); x.arc(p[0], p[1], r, 0, 7); x.fill(); };
const cube = (x: Ctx, cam: Cam, lo: number[], hi: number[]) => {
  const q = Array.from({ length: 8 }, (_, i) => project(cam, [i & 1 ? hi[0] : lo[0], i & 2 ? hi[1] : lo[1], i & 4 ? hi[2] : lo[2]]));
  for (const [a, b] of [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]]) seg(x, q[a], q[b]);
};
const style = (x: Ctx, color: string, w: number, a = 1) => { x.strokeStyle = x.fillStyle = color; x.lineWidth = w; x.globalAlpha = clamp(a); x.lineCap = 'round'; x.lineJoin = 'round'; };
const PAIRS: V3[] = [[-6.9, 2.5, 21], [0, 0.4, 13.2], [9.4, 0.1, 5.4], [-9.6, 18.8, 5.4]];
/** Height of the nave under the ridge, and the widest part of the front, in film units; Cloud.metre turns them into metres. */
const NAVE = 9.3, WIDE = 19.2;
const metres = (v: number, c: Cloud) => `${(v / c.metre).toFixed(1).replace('.', ',')} m`;
const POINT: V3 = [1.8, 0, 8];

const box = (x: Ctx, cam: Cam, [lo, hi]: [V3, V3], k: number) => { const m = lo.map((v, i) => (v + hi[i]) / 2); cube(x, cam, m.map((v, i) => v + (lo[i] - v) * k), m.map((v, i) => v + (hi[i] - v) * k)); };
function lines(x: Ctx, t: number, real: number, cam: Cam, c: Cloud) {
  x.save();
  const mem = during(t, 16.7, 24.4, 0.4, 0.4), again = during(t, 32.3, 36.3, 0.3, 0.4);
  if (mem > 0) { style(x, C.wh, 5, mem); box(x, cam, BOX, mix(1.35, 1, land(t - 16.7, 9))); }
  if (again > 0) { style(x, C.wh, 5, again); box(x, cam, MEMORY, mix(1.35, 1, land(t - 32.3, 9))); }
  if (t > 36 && t < 58) {
    // boxes of the real nodes: the whole site down to level 2, then the node of the church
    const s1 = S1(t), s2 = S2(t), g1 = G1(t), g2 = G2(t);
    const boxes = (l: number, a: number, own: boolean) => {
      if (a <= 0) return;
      style(x, C.da, l > 3 ? 3 : 4, a); const s = SIDE / 2 ** l;
      for (const [m, i, j, k, , church] of c.nodes) if (m === l && (!own || church > 4000)) {
        const at = [i, j, k].map((v, n) => {
          const q = v << (4 - l), h = q - HOME[n]; let o = LO[n] + v * s;
          if (n < 2) o += (l > 0 ? ((q >> 3) - 1) * s1 : 0) + (l > 1 ? ((q >> 2) - 2) * s2 : 0);
          if (l > 2) o += ((h >> 1) - 0.5) * g1 + (n === 2 ? 0.5 * g1 : 0);
          return l > 3 ? o + ((h & 1) - 0.5) * g2 + (n === 2 ? 0.5 * g2 : 0) : o;
        });
        cube(x, cam, at, at.map((v) => v + s));
      }
    };
    boxes(0, during(t, 36.6, 38.9, 0.7, 0.5), false); boxes(1, during(t, 38.4, 40, 0.4, 0.5), false); boxes(2, during(t, 39.5, 41, 0.4, 0.5), false);
    boxes(2, during(t, 40.6, 42.4, 0.4, 0.6), true); boxes(3, during(t, 41.8, 43.5, 0.4, 0.6), true);
    boxes(4, 0.7 * Math.max(during(t, 42.9, 46, 0.5, 0.9), 0.8 * during(t, 52.6, 57.1, 0.8, 0.6)), true);
    const eye = during(t, 45.9, 52, 0.5, 0.6);
    if (eye > 0) {
      const r = 62 * V(t, 45.9, 46.9, OUT), yaw = look(t), e = project(cam, EYE);
      const q = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => project(cam, [EYE[0] + r * Math.cos((yaw + a * HALF) * RAD), EYE[1] + r * Math.sin((yaw + a * HALF) * RAD), EYE[2] + (b > 0 ? 8 : -9) * (r / 62)]));
      style(x, C.cr, 1, eye * 0.1); x.beginPath(); x.moveTo(e[0], e[1]); q.forEach((v) => x.lineTo(v[0], v[1])); x.closePath(); x.fill();
      style(x, C.cr, 4, eye); for (let i = 0; i < 4; i++) { seg(x, e, q[i]); seg(x, q[i], q[(i + 1) % 4]); }
      dot(x, e, 17 * land(t - 45.9, 12, 0.6));
    }
  }
  if (t > 63.2 && t < 65.6) PAIRS.forEach((q, n) => {
    const u = t - 63.3 - 0.18 * n; if (u <= 0) return;
    const at = (drone: boolean) => { const m = { x: q[0], y: q[1], z: q[2] }; shift(m, drone, fitting(t), 1 / c.scale); return project(cam, [m.x, m.y, m.z]); }, a = at(true), b = at(false);
    style(x, C.fe, 6, 1 - smooth(t, 65.1, 65.5)); seg(x, a, b, V(u, 0.1, 0.5, OUT)); dot(x, a, 14 * land(u, 14, 0.55)); dot(x, b, 14 * land(u - 0.12, 14, 0.55));
  });
  const rule = V(t, 71.1, 71.7) * (1 - V(t, 72.8, 73.1, IN));
  if (rule > 0) {
    // cream with a dark edge: it reads on the dark nave and on the light page
    const p = (y: number, z: number) => project(cam, [0.1, y, z]), h = NAVE * rule;
    for (const [color, w] of [[C.tt, 20], [C.cr, 9]] as const) { style(x, color, w); seg(x, p(14, 0), p(14, h)); seg(x, p(12.9, 0), p(15.1, 0)); seg(x, p(12.9, h), p(15.1, h)); }
  }
  if (t > 82.9 && t < 85.6) {
    const a = 1 - smooth(t, 85.1, 85.4), l = project(cam, [-9.6, 0, 0]), r = project(cam, [9.6, 0, 0]), top = project(cam, [9.6, 0, 21])[1], y = l[1], u = V(t, 83.3, 84), v = V(t, 83.5, 84.2), X = r[0] + 62;
    style(x, C.tt, 4, a); seg(x, [0, y + 2], [W, y + 2], V(t, 82.9, 83.6));
    if (u > 0) { seg(x, [l[0], y + 70], [r[0], y + 70], u); seg(x, [l[0], y + 54], [l[0], y + 86]); if (u > 0.98) seg(x, [r[0], y + 54], [r[0], y + 86]); }
    if (v > 0) { seg(x, [X, y], [X, top], v); seg(x, [X - 16, y], [X + 16, y]); if (v > 0.98) seg(x, [X - 16, top], [X + 16, top]); }
    x.font = '34px JBMono'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.globalAlpha = a * smooth(t, 83.8, 84.1); x.fillText(metres(WIDE, c), (l[0] + r[0]) / 2, y + 112);
    x.translate(X + 40, (y + top) / 2); x.rotate(-Math.PI / 2); x.globalAlpha = a * smooth(t, 84, 84.3); x.fillText(metres(21, c), 0, 0);
  }
  x.restore(); x.save();
  const path = V(real, 95.4, 97.4, SOFT), pa = 1 - smooth(real, 97.9, 98.6);
  if (path > 0 && pa > 0) {
    style(x, C.fe, 9, pa); x.beginPath(); for (let i = 0; i <= 160 * path; i++) { const p = project(cam, flight(i / 160)); i ? x.lineTo(p[0], p[1]) : x.moveTo(p[0], p[1]); } x.stroke();
    for (const s of [0, 0.33, 0.66, 1]) {
      const k = path >= s ? land((path - s) * 1.5 + (path >= 1 ? real - 97.4 : 0) + 0.02, 12, 0.65) : 0; if (k <= 0) continue;
      const e = flight(s), d = [-e[0], 11 - e[1], 8 - e[2]], n = Math.hypot(...d), f = d.map((v) => v / n), h = Math.hypot(f[0], f[1]), r = [f[1] / h, -f[0] / h, 0], u = [r[1] * f[2], -r[0] * f[2], r[0] * f[1] - r[1] * f[0]];
      const q = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => project(cam, e.map((v, i) => v + 4.5 * k * (f[i] + a * 0.32 * r[i] + b * 0.5 * u[i])))), o = project(cam, e);
      style(x, C.fe, 4, pa); q.forEach((v, i) => { seg(x, o, v); seg(x, v, q[(i + 1) % 4]); }); dot(x, o, 14 * k);
    }
  }
  x.restore();
}

// ---------------------------------------------------------------- spiral of versions, then the symbol
const N = 845, GOLD = Math.PI * (3 - Math.sqrt(5)), MID_X = 540, MID_Y = 1040, T0 = 117.5, FORM = 3;
const VERSIONS: [number, string][] = [[174, '0.1'], [178, ''], [420, '0.2'], [719, '0.3'], [725, '0.4'], [756, '0.5'], [803, '0.6'], [806, ''], [809, ''], [815, ''], [819, ''], [821, ''], [830, ''], [845, '']];
const BORN = VERSIONS.reduce<number[]>((l, [, name], i) => [...l, i ? l[i - 1] + (VERSIONS[i - 1][1] ? 0.2 : 0.08) : 114.9], []);
const turn = (t: number) => 0.07 * (t - 112.4) + 0.5 * (1 - V(t, 112.3, 114.2, OUT));
/** Positions around the centre, before the common turn. */
function spiral(t: number) {
  const g = land(t - 111.75, 7, 0.85), home = (i: number) => { const r = 16.6 * Math.sqrt(i - 0.4) * (0.86 + 0.14 * g); return [r * Math.cos(i * GOLD), r * Math.sin(i * GOLD)]; };
  const big = VERSIONS.map(([i, name], n) => ({ i, name, p: home(i), k: land(t - BORN[n], 11, 0.68), r: name ? 46 : 16 }));
  const list = Array.from({ length: N }, (_, n) => {
    const i = n + 1, v = big.find((b) => b.i === i); if (v) return { x: v.p[0], y: v.p[1], r: Math.max(5.8 * g, v.r * v.k), v: v.k };
    let [x, y] = home(i);
    for (const b of big) { const a = x - b.p[0], c = y - b.p[1], d = Math.hypot(a, c) || 1, m = b.k * (b.name ? 56 * Math.exp(-d / 60) : 18 * Math.exp(-d / 26)); x += (a / d) * m; y += (c / d) * m; }
    return { x, y, r: 5.8 * g, v: 0 };
  });
  return { list, big };
}
let end: ReturnType<typeof spiral> | null = null;
const Q0 = 620, MARK = [198, 700];
const Versions: React.FC<{ t: number } & Assets> = ({ t, dots, pair }) => <Paint draw={(x) => {
  const u = t - T0, cs = (a: number, p: { x: number; y: number }) => [p.x * Math.cos(a) - p.y * Math.sin(a), p.x * Math.sin(a) + p.y * Math.cos(a)];
  if (u < 0) {
    const s = spiral(t), a = turn(t);
    for (const one of [false, true]) for (const p of s.list) if (p.v > 0 === one) { const q = cs(a, p); x.fillStyle = `rgb(${TEAL.map((v, i) => Math.round(mix(v, APRICOT[i], clamp(p.v * 1.5)))).join()})`; dot(x, [MID_X + q[0], MID_Y + q[1]], p.r); }
    x.fillStyle = C.tt; x.textAlign = 'center'; x.textBaseline = 'middle';
    for (const b of s.big) if (b.name && b.k > 0.05) { const q = cs(a, { x: b.p[0], y: b.p[1] }); x.font = `${36 * clamp(b.k, 0, 1.1)}px JBMono`; x.fillText(b.name, MID_X + q[0], MID_Y + q[1] + 2); }
    return;
  }
  // every dot goes to one disc, and grows while it gathers and turns
  end ??= spiral(T0);
  const sway = 0.02 * Math.sin((t - 122) * 0.9) * smooth(t, 122, 123.5), go = V(t, 121.2, 122.2), cx = mix(MID_X, MARK[0], go), cy = mix(MID_Y, MARK[1], go), size = mix(Q0, 236, go), tile = land(t - 120.45, 9, 0.7), dark = smooth(t, 120.5, 121);
  if (tile > 0) { const s = (size / 0.96) * 0.96 * tile; x.fillStyle = C.tq; x.beginPath(); x.roundRect(cx - s / 2, cy - s / 2, s, s, s * 0.22); x.fill(); }
  const a0 = turn(T0), spin = 1.5 * Math.PI * V(u, 0, FORM, IO) + 0.07 * u * (1 - V(u, 0, FORM)), swirl = 2.2 * Math.sin(Math.PI * clamp(u / FORM)) ** 2;
  dots.forEach(([dx, dy, dr, op], j) => {
    const p = end!.list[pair[j] - 1], s = cs(a0, p), b = cs(-1.5 * Math.PI, { x: (dx / 100 - 0.5) * Q0, y: (dy / 100 - 0.5) * Q0 });
    const e = V(u, 0.05 + 0.4 * (Math.hypot(p.x, p.y) / 480) + 0.1 * noise(j), FORM - 0.1, SOFT), k = 1 + 0.1 * Math.sin(Math.PI * e);
    const q = { x: mix(s[0], b[0], e) * k, y: mix(s[1], b[1], e) * k }, h = Math.hypot(q.x, q.y), z = cs(spin + sway + swirl * Math.exp(-((h / 235) ** 1.25)), q), f = size / Q0;
    const from = p.v > 0 ? APRICOT : TEAL, m = smooth(e, 0.3, 0.95), breath = u > FORM ? 1 + 0.14 * Math.sin(t * 2 + noise(j) * 6.3) * smooth(t, 121, 122) : 1;
    const col = from.map((v, i) => Math.round(mix(mix(v, LIGHT[i], m), DARK[i], dark)));
    x.globalAlpha = mix(1, op, smooth(e, 0.4, 1)); x.fillStyle = `rgb(${col.join()})`; dot(x, [cx + z[0] * f, cy + z[1] * f], mix(p.r, (dr / 100) * Q0, e) * f * breath);
  });
  x.globalAlpha = 1;
  const num = 1 - smooth(u, 0, 0.22);
  if (num > 0) { x.globalAlpha = num; x.fillStyle = C.tt; x.font = '36px JBMono'; x.textAlign = 'center'; x.textBaseline = 'middle'; for (const b of end.big) if (b.name) { const q = cs(a0 + spin, { x: b.p[0], y: b.p[1] }); x.fillText(b.name, MID_X + q[0], MID_Y + q[1] + 2); } x.globalAlpha = 1; }
}} />;

// ---------------------------------------------------------------- text
type Tone = 'dark' | 'light';
const TONE = { dark: { fg: C.cr, ac: C.da }, light: { fg: C.tt, ac: C.tf } };
const TAGS: [number, number, string, Tone][] = [
  [4.2, 31.1, '#NUVEMDEPONTOS', 'dark'], [32, 57.1, '#COMOFUNCIONA', 'dark'], [58.2, 68.7, '#REGISTRO', 'light'], [69, 72.9, '#MEDIÇÃO', 'light'], [73.2, 76.9, '#CLASSIFICAÇÃO', 'light'],
  [77.2, 81.3, '#COMPARAÇÃO', 'light'], [81.6, 85.3, '#ORTOFOTO', 'light'], [85.6, 97.8, '#RENDER', 'light'], [100.05, 104.9, '#FUNÇÕES', 'dark'], [112.4, 129.9, '#CÓDIGOABERTO', 'dark'],
];
const TITLES: { t: number; out: number; lines: string[]; tone: Tone; size?: number; top?: number }[] = [
  { t: 4.5, out: 8.6, lines: ['Documentar', 'construções', 'existentes.'], tone: 'dark' },
  { t: 9.9, out: 14.6, lines: ['Cada ponto', 'é uma medida.'], tone: 'dark', size: 124 },
  { t: 19.6, out: 23.9, lines: ['A nuvem não cabe', 'na memória.'], tone: 'dark' },
  { t: 24.6, out: 30.8, lines: ['Reduzir antes de', 'olhar custa detalhe.'], tone: 'dark' },
  { t: 32.9, out: 35.7, lines: ['A nuvem pode ser', 'maior que a memória.'], tone: 'dark', size: 84, top: 480 },
  { t: 38.4, out: 44.6, lines: ['Octree: cada cubo', 'se divide em oito.'], tone: 'dark', size: 104 },
  { t: 45.8, out: 51.4, lines: ['Só carrega o que', 'a câmera vê.'], tone: 'dark' },
  { t: 52.4, out: 56.9, lines: ['Escrito em Rust, usa', 'todos os núcleos.'], tone: 'dark' },
  { t: 61.2, out: 68.5, lines: ['Juntar levantamentos', 'diferentes.'], tone: 'light' },
  { t: 69.2, out: 72.8, lines: ['Cortar e medir.'], tone: 'light' },
  { t: 73.4, out: 76.8, lines: ['Separar construção,', 'solo e vegetação.'], tone: 'light' },
  { t: 77.4, out: 81.2, lines: ['Ver o que mudou', 'entre duas datas.'], tone: 'light' },
  { t: 81.8, out: 85.2, lines: ['Extrair a ortofoto.'], tone: 'light' },
  { t: 87.2, out: 94.2, lines: ['Renderizar a nuvem.'], tone: 'light' },
  { t: 94.8, out: 97.7, lines: ['Criar o voo', 'de câmera.'], tone: 'light' },
  { t: 100.25, out: 104.8, lines: ['Isto é só uma parte.'], tone: 'dark' },
  { t: 112.7, out: 117.3, lines: ['Livre, aberto', 'e em evolução.'], tone: 'dark' },
  { t: 122.3, out: 999, lines: ['Baixe, teste e conte', 'o que falhou.'], tone: 'dark', top: 950 },
];
const CHIPS: { t: number; out: number; x: number; y: number; icon: string; text: string | ((t: number, c: Cloud) => string); tone: Tone; bg: string; /** Dark leader with a cream edge, for a busy picture. */ edge?: boolean; to?: (t: number, c: Cloud) => V3 }[] = [
  { t: 5.6, out: 8.5, x: 80, y: 1600, icon: 'cube', text: 'Igreja de Almofala, Itarema (CE)', tone: 'dark', bg: C.tt },
  { t: 11.3, out: 12.8, x: 560, y: 1290, icon: 'target', text: 'Posição e cor', tone: 'dark', bg: C.tt, to: () => POINT },
  { t: 17.2, out: 24.2, x: 80, y: 1560, icon: 'cpu', text: 'Memória do computador', tone: 'dark', bg: C.tt, to: undefined },
  { t: 32.5, out: 35.6, x: 80, y: 684, icon: 'cpu', text: 'Memória', tone: 'dark', bg: C.tf },
  { t: 32.8, out: 35.6, x: 80, y: 1700, icon: 'hard-drives', text: 'Disco: a nuvem inteira', tone: 'dark', bg: C.tf },
  { t: 37.1, out: 38.6, x: 80, y: 1660, icon: 'cube', text: 'O cubo envolve todo o terreno', tone: 'dark', bg: C.tf, to: () => LO },
  { t: 19.4, out: 24.2, x: 640, y: 560, icon: 'stack', text: 'Isto fica de fora', tone: 'dark', bg: C.tt, to: () => [0, 0.5, 12.9] },
  { t: 27.6, out: 30.7, x: 80, y: 1420, icon: 'stack', text: 'Reduzida', tone: 'dark', bg: C.tt },
  { t: 27.8, out: 30.7, x: 590, y: 1420, icon: 'cube', text: 'Completa', tone: 'dark', bg: C.tt },
  { t: 46.3, out: 51.6, x: 80, y: 1600, icon: 'camera', text: 'Câmera', tone: 'dark', bg: C.tf, to: () => EYE },
  { t: 62.7, out: 64.7, x: 80, y: 490, icon: 'camera', text: 'Drone', tone: 'light', bg: C.cr, to: (t, c) => moved([-6.9, 2.5, 19], true, t, c) },
  { t: 62.9, out: 64.7, x: 80, y: 1640, icon: 'scan', text: 'SLAM', tone: 'light', bg: C.cr, to: (t, c) => moved([-9.4, 8, 2], false, t, c) },
  { t: 65.6, out: 67.9, x: 80, y: 490, icon: 'target', text: (t) => `Ajuste fino: iteração ${Math.max(1, ITER.filter((s) => t >= s).length)}`, tone: 'light', bg: C.cr },
  { t: 66.4, out: 68.5, x: 80, y: 1560, icon: 'ruler', text: (t, c) => `Escala do drone: ${mix(c.scale, 1, fitting(t).m[4]).toFixed(2).replace('.', ',')}`, tone: 'light', bg: C.cr },
  { t: 67.6, out: 68.6, x: 80, y: 1650, icon: 'target', text: (_, c) => `Erro (RMSE): ${(100 * c.rmse).toFixed(1).replace('.', ',')} cm`, tone: 'light', bg: C.cr },
  { t: 71.4, out: 72.9, x: 690, y: 1420, icon: 'ruler', text: (_, c) => `Altura: ${metres(NAVE, c)}`, tone: 'dark', bg: C.tt, edge: true, to: () => [0.1, 14, NAVE / 2] },
  { t: 74.6, out: 76.9, x: 80, y: 500, icon: 'buildings', text: 'Construção', tone: 'light', bg: C.cr, to: () => [-6.9, 2.5, 19] },
  { t: 75.5, out: 76.9, x: 740, y: 740, icon: 'plant', text: 'Vegetação', tone: 'light', bg: C.cr, to: () => [41.4, 18, 6] },
  { t: 75, out: 76.9, x: 700, y: 1480, icon: 'map-trifold', text: 'Solo', tone: 'light', bg: C.cr },
  { t: 79.2, out: 81.2, x: 80, y: 1640, icon: 'cube', text: 'Imagem ilustrativa', tone: 'light', bg: C.cr },
  { t: 88.3, out: 90.4, x: 80, y: 450, icon: 'lightbulb', text: 'Luz do dia', tone: 'light', bg: C.cr },
  { t: 91.1, out: 91.6, x: 80, y: 650, icon: 'scan', text: 'Raio X', tone: 'dark', bg: C.tt },
  { t: 92.3, out: 92.7, x: 80, y: 650, icon: 'stack', text: 'Ilustração', tone: 'light', bg: C.wh },
  { t: 124.6, out: 999, x: 80, y: 1220, icon: 'link-simple', text: 'Link na bio', tone: 'dark', bg: C.tf },
  { t: 113.6, out: 117.3, x: 80, y: 1600, icon: 'stack', text: 'Cada ponto, uma mudança no código', tone: 'dark', bg: C.tf },
];
const moved = (p: V3, drone: boolean, t: number, c: Cloud): V3 => { const m = { x: p[0], y: p[1], z: p[2] }; shift(m, drone, fitting(t), 1 / c.scale); return [m.x, m.y, m.z]; };

const Tag: React.FC<{ t: number; a: number; out: number; text: string; color: string }> = ({ t, a, out, text, color }) => {
  if (t < a || t > out + 0.35) return null;
  const q = IN(clamp((t - out) / 0.3));
  return <div style={{ position: 'absolute', left: 80, top: 150, font: '26px JBMono', letterSpacing: '.02em', color, paddingBottom: 12 }}>
    <div style={{ overflow: 'hidden' }}><div style={{ transform: `translateY(${105 * (1 - V(t, a + 0.12, a + 0.7, OUT)) - 105 * q}%)` }}>{text}</div></div>
    <div style={{ position: 'absolute', left: 0, bottom: 0, height: 3, background: color, width: `${100 * V(t, a, a + 0.6, OUT) * (1 - q)}%` }} />
  </div>;
};
/** Words rise from behind a line, at the pace of speech, in the accent colour while they are spoken. */
const Title: React.FC<{ t: number; at: number; out: number; lines: string[]; fg: string; ac: string; size?: number; top?: number }> = ({ t, at, out, lines, fg, ac, size = 92, top = 240 }) => {
  if (t < at || t > out + 0.6) return null;
  let when = at, n = 0;
  return <div style={{ position: 'absolute', left: 80, top, fontFamily: 'OutfitXB', fontSize: size, lineHeight: 1.06, letterSpacing: '-.012em' }}>
    {lines.map((l) => <div key={l} style={{ whiteSpace: 'nowrap', height: size * 1.06 }}>{l.split(' ').map((w) => {
      const a = when, d = 0.15 + 0.052 * w.replace(/[^\p{L}]/gu, '').length, s = smooth(t, a + d, a + d + 0.4), q = IN(clamp((t - out - 0.02 * n) / 0.3)); when += d + (/[,.]$/.test(w) ? 0.22 : 0.02); n++;
      const c = rgb(ac).map((v, i) => Math.round(mix(v, rgb(fg)[i], s)));
      return <span key={w + n} style={{ display: 'inline-block', overflow: 'hidden', verticalAlign: 'top', padding: '.12em .04em .22em 0', margin: '-.12em .18em -.22em 0' }}>
        <span style={{ display: 'inline-block', color: `rgb(${c.join()})`, transform: `translateY(${135 * (1 - V(t, a, a + 0.55, OUT)) - 135 * q}%)` }}>{w}</span></span>;
    })}</div>)}
  </div>;
};
const Chip: React.FC<{ t: number; at: number; out: number; x: number; y: number; icon: string; text: string; color: string; bg: string; ac: string; edge?: boolean; to?: number[] }> = ({ t, at, out, x, y, icon, text, color, bg, ac, edge, to }) => {
  if (t < at || t > out + 0.3) return null;
  const src = staticFile(`lina/ic_${icon}.png`), mask = `url(${src})`, k = V(t, at + 0.1, at + 0.65, OUT), a = smooth(t, at + 0.1, at + 0.3) * (1 - smooth(t, out, out + 0.26)), l = V(t, at, at + 0.5, OUT);
  const from = [x + 40, to && to[1] < y ? y : y + 66];
  return <>
    {to && <svg width={W} height={H} style={{ position: 'absolute', inset: 0, opacity: a }}>{(edge ? [[C.cr, 13, 0], [C.tt, 6, 21]] as const : [[ac, 3, 9]] as const).map(([c, w, r]) => <React.Fragment key={c}><line x1={to[0]} y1={to[1]} x2={mix(to[0], from[0], l)} y2={mix(to[1], from[1], l)} stroke={c} strokeWidth={w} /><circle cx={to[0]} cy={to[1]} r={r * l} fill={c} /></React.Fragment>)}{edge && <circle cx={to[0]} cy={to[1]} r={14 * l} fill={C.cr} />}</svg>}
    <div style={{ position: 'absolute', left: x, top: y + 26 * (1 - k), opacity: a, height: 66, boxSizing: 'border-box', padding: '0 24px 0 21px', display: 'flex', alignItems: 'center', gap: 12, border: `3px solid ${color}`, borderRadius: 12, background: bg, font: '36px OutfitLight', color, whiteSpace: 'nowrap' }}>
      <div style={{ width: 44, height: 44, background: color, maskImage: mask, WebkitMaskImage: mask }}><Img src={src} style={{ opacity: 0 }} /></div>{text}
    </div>
  </>;
};
const Texts: React.FC<{ t: number; cam: Cam; cloud: Cloud }> = ({ t, cam, cloud }) => <>
  {TAGS.map(([a, out, text, own]) => <Tag key={text} t={t} a={a} out={out} text={text} color={TONE[own].ac} />)}
  {TITLES.map((s) => <Title key={s.t} t={t} at={s.t} out={s.out} lines={s.lines} size={s.size} top={s.top} {...TONE[s.tone]} />)}
  {CHIPS.map((s) => { const q = TONE[s.tone]; return t >= s.t && t < s.out + 0.3 ? <Chip key={s.t + s.icon} t={t} at={s.t} out={s.out} x={s.x} y={s.y} color={q.fg} ac={q.ac} icon={s.icon} text={typeof s.text === 'string' ? s.text : s.text(t, cloud)} bg={s.bg} edge={s.edge} to={s.to && project(cam, s.to(t, cloud))} /> : null; })}
</>;

// ---------------------------------------------------------------- single scenes
const Cores: React.FC<{ t: number }> = ({ t }) => {
  const a = 1 - smooth(t, 56.6, 56.9);
  return t < 53 || t > 57 ? null : <div style={{ position: 'absolute', left: 80, top: 480, opacity: a }}>
    <div style={{ display: 'flex', gap: 14 }}>{Array.from({ length: 8 }, (_, i) => <div key={i} style={{ width: 52, height: 52, borderRadius: 12, border: `3px solid ${C.da}`, boxSizing: 'border-box', overflow: 'hidden', position: 'relative', transform: `scale(${land(t - 53 - 0.035 * i, 12, 0.65)})` }}>
      <div style={{ position: 'absolute', left: 0, right: 0, bottom: 0, background: C.da, height: `${100 * V(t, 53.3, 55.2 + 0.9 * noise(i + 40), SOFT)}%` }} /></div>)}</div>
    <div style={{ font: '36px OutfitLight', color: C.cr, marginTop: 14, opacity: smooth(t, 53.4, 53.8) }}>Núcleos do processador</div>
  </div>;
};
const Scale: React.FC<{ t: number }> = ({ t }) => {
  const a = 1 - smooth(t, 81.1, 81.4), k = V(t, 78.7, 79.6);
  return t < 78.7 || t > 81.5 ? null : <div style={{ position: 'absolute', left: 80, top: 472, width: 560, opacity: a, color: C.tt }}>
    <div style={{ height: 36, clipPath: `inset(0 ${100 - 100 * k}% 0 0)`, background: `linear-gradient(90deg, ${C.tf}, ${C.tq} 25%, rgb(${BONE.join()}) 50%, ${C.da} 75%, ${C.fe})` }} />
    <div style={{ opacity: smooth(t, 79.2, 79.5) }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', font: '28px JBMono', marginTop: 8 }}><span>recuou</span><span>igual</span><span>avançou</span></div>
      <div style={{ font: '34px OutfitLight', marginTop: 4 }}>Distância M3C2</div>
    </div>
  </div>;
};
/** What the colours of the blocks mean. */
const Legend: React.FC<{ t: number }> = ({ t }) => t < 48.6 || t > 51.8 ? null : <div style={{ position: 'absolute', left: 80, top: 470, display: 'flex', gap: 40, opacity: 1 - smooth(t, 51.4, 51.7) }}>
  {([['Perto', C.cr], ['Médio', C.da], ['Longe', C.tq]] as const).map(([name, color], i) => <div key={name} style={{ display: 'flex', alignItems: 'center', gap: 14, font: '36px OutfitLight', color: C.cr, opacity: smooth(t, 48.6 + 0.3 * i, 48.9 + 0.3 * i) }}>
    <div style={{ width: 32, height: 32, background: color, transform: `scale(${land(t - 48.6 - 0.3 * i, 12, 0.65)})` }} />{name}</div>)}
</div>;
const LIST = [['folder-open', 'Abrir', 'LAS, LAZ, E57, PLY'], ['intersect', 'Registrar', 'pares, ICP, escala, georreferência'], ['broom', 'Limpar', 'laço, ruído, sobreposição, objetos soltos'], ['tag', 'Classificar', 'solo, vegetação, altura sobre o solo'], ['ruler', 'Medir', 'distâncias, seções, planicidade, verticalidade'], ['chart-line-up', 'Analisar', 'M3C2, planos, rugosidade, curvas de nível'], ['export', 'Exportar', 'LAS, LAZ, ortofoto, relatório, imagem, vídeo']];
const List: React.FC<{ t: number }> = ({ t }) => <>{LIST.map(([icon, a, b], i) => {
  const u = t - 101.1 - 0.17 * i, q = IN(clamp((t - 104.8 - 0.02 * i) / 0.28)); if (u <= 0) return null;
  const y = (d: number) => `translateY(${110 * (1 - V(u, d, d + 0.6, OUT)) - 110 * q}%)`;
  return <div key={a} style={{ position: 'absolute', left: 80, top: 420 + 170 * i, width: 920, color: C.cr }}>
    <div style={{ height: 2, background: C.tq, opacity: 0.6, width: `${100 * V(u, 0, 0.8, OUT) * (1 - q)}%` }} />
    <div style={{ position: 'absolute', left: 0, top: 40, width: 64, height: 64, background: C.da, maskImage: `url(${staticFile(`lina/ic_list-${icon}.png`)})`, WebkitMaskImage: `url(${staticFile(`lina/ic_list-${icon}.png`)})`, transform: `scale(${land(u - 0.1, 12, 0.7) * (1 - q)})` }}><Img src={staticFile(`lina/ic_list-${icon}.png`)} style={{ opacity: 0 }} /></div>
    <div style={{ overflow: 'hidden', font: '54px OutfitXB', color: C.da, margin: '14px 0 0 100px' }}><div style={{ transform: y(0) }}>{a}</div></div>
    <div style={{ overflow: 'hidden', font: '38px OutfitLight', whiteSpace: 'nowrap', marginLeft: 100 }}><div style={{ transform: y(0.08) }}>{b}</div></div>
  </div>;
})}</>;
const Name: React.FC<{ t: number }> = ({ t }) => <div style={{ position: 'absolute', top: 560, left: 346, font: '196px RobotoSlab', letterSpacing: '-.02em', color: C.cr, overflow: 'hidden', whiteSpace: 'nowrap' }}>
  {[...'nebula'].map((c, i) => <span key={i} style={{ display: 'inline-block', transform: `translateY(${110 * (1 - (t > 121.85 + 0.055 * i ? land(t - 121.85 - 0.055 * i, 10, 0.78) : 0))}%)` }}>{c}</span>)}
</div>;
/** The first time the narration says the name: only the word, so that the symbol is still new at the end. */
const First: React.FC<{ t: number }> = ({ t }) => t < 31.3 || t > 36.1 ? null : <div style={{ position: 'absolute', top: 205, left: 74, font: '236px RobotoSlab', lineHeight: 1.1, letterSpacing: '-.02em', color: C.cr, overflow: 'hidden', whiteSpace: 'nowrap', paddingRight: 20 }}>
  {[...'nebula'].map((c, i) => <span key={i} style={{ display: 'inline-block', transform: `translateY(${115 * (1 - (t > 31.35 + 0.05 * i ? land(t - 31.35 - 0.05 * i, 10, 0.78) : 0)) - 115 * IN(clamp((t - 35.7 - 0.02 * i) / 0.3))}%)` }}>{c}</span>)}
</div>;
/** The last background is the first one, so that the film can loop. */
const END = 137.9;
/** Start, end, title, and each logo with its largest width and height. */
const CARDS: [number, number, string, [string, number, number][]][] = [[130.45, 133.1, 'Desenvolvimento', [['big_ufc.png', 600, 300], ['lina_bloco.svg', 600, 300]]], [133.1, 135.3, 'Realização', [['big_cc.png', 700, 300], ['big_doc.png', 640, 300]]], [135.3, END, 'Apoio', [['big_secult.png', 640, 300], ['big_funcap.png', 450, 225]]]];
const Logos: React.FC<{ t: number }> = ({ t }) => <>{CARDS.map(([a, b, title, list]) => {
  if (t < a || t > b) return null;
  const q = IN(clamp((t - b + 0.28) / 0.28)), item = (d: number): React.CSSProperties => { const k = V(t, a + d, a + d + 0.65, OUT); return { opacity: smooth(t, a + d, a + d + 0.3) * (1 - q), transform: `translateY(${30 * (1 - k) - 24 * q}px) scale(${1 + 0.02 * (t - a - d)})` }; };
  return <AbsoluteFill key={title} style={{ alignItems: 'center', justifyContent: 'center', gap: 90 }}>
    <div style={{ font: '42px OutfitBlack', color: C.tt, ...item(0) }}>{title}</div>
    {list.map(([f, w, h], i) => <Img key={f} src={staticFile(`logos/${f}`)} style={{ width: w, maxHeight: h, objectFit: 'contain', ...item(0.12 + 0.12 * i) }} />)}
  </AbsoluteFill>;
})}</>;

// ---------------------------------------------------------------- the film
type Pad = 'tt' | 'tf' | 'cr' | undefined;
/** A new background spreads from one place of the picture. over: it also covers the points. */
const SPREAD: { a: number; b: number; pad: Pad; at: V3 | null; over?: boolean }[] = [
  { a: 31.9, b: 33.5, pad: 'tf', at: DOOR }, { a: 57, b: 58.2, pad: 'cr', at: [0, 14, 6] }, { a: 99.5, b: 100.2, pad: 'tt', at: null, over: true },
  { a: 111.6, b: 112.5, pad: 'tf', at: null, over: true }, { a: 129.9, b: 130.8, pad: undefined, at: null, over: true }, { a: END, b: END + 0.9, pad: 'tt', at: null, over: true },
];
/** The three ways to draw the cloud share the picture below the title: daylight up to the first edge, X-ray up to the second, illustration after it. */
const TOP = 620;
const edges = (t: number) => [keys(t, W, [[90.5, 91.5, 0], [92.9, 93.5, W / 3], [94, 94.5, W]]), keys(t, W, [[91.7, 92.6, 0], [92.9, 93.5, (W * 2) / 3], [94, 94.5, W]])];

export const Film: React.FC<{ at?: number }> = ({ at }) => {
  const frame = useCurrentFrame(), assets = useAssets(), real = at ?? frame / 30, t = clock(real);
  if (!assets) return null;
  const { cloud } = assets, cam = camera(t, real), hasCloud = t < 100.2, last = SPREAD.filter((s) => t >= s.a).pop(), done = SPREAD.filter((s) => t >= s.b).pop();
  const pad: Pad = done ? done.pad : 'tt', moving = last && t < last.b ? last : null;
  const [ox, oy] = moving?.at ? project(cam, moving.at) : moving?.a === 129.9 ? MARK : [540, 960];
  const clip = moving ? `circle(${(20 + Math.hypot(Math.max(ox, W - ox), Math.max(oy, H - oy))) * V(t, moving.a, moving.b, SOFT)}px at ${ox}px ${oy}px)` : undefined;
  const cloudLayer = (mode?: 'xray' | 'ink' | 'few') => <Paint draw={(x) => {
    if (mode === 'xray') draw(x, cloud, cam, { scene: 'church', size: 0.16, min: 3, n: Math.round(cloud.n * 0.17), mode, ink: APRICOT });
    else if (mode === 'ink') draw(x, cloud, cam, { scene: 'church', size: 0.034, min: 1.1, mode, ink: DARK });
    else draw(x, cloud, cam, points(t, real, cloud, mode === 'few'));
    if (!mode && t > 32.9 && t < 36) draw(x, cloud, cam, copies(t));
    if (!mode) lines(x, t, real, cam, cloud);
  }} />;
  const X = t > 25.9 && t < 32 ? split(t) : 0, bar = 1360 * V(t, 25.4, 26.2) * (1 - V(t, 31.4, 32, IN)), veil = 0.86 * during(t, 9.2, 15, 0.8, 0.8);
  const [x1, x2] = t > 90.5 && t < 94.5 ? edges(t) : [W, W];
  const part = (key: string, a: number, b: number, top: number, what: React.ReactNode) => b - a > 0.5 && <div key={key} style={{ position: 'absolute', inset: 0, clipPath: `inset(${top}px ${W - b}px 0 ${a}px)` }}>{what}</div>;
  const rule = (at: number, h: number) => <div style={{ position: 'absolute', left: at - 2, bottom: 0, width: 4, height: h, background: C.wh }} />;
  return <Ground pad={pad}>
    {moving && !moving.over && <div style={{ position: 'absolute', inset: 0, clipPath: clip }}><Ground pad={moving.pad} /></div>}
    {hasCloud && (x1 < 1 ? null : X > 0.5 ? part('full', X, W, 0, cloudLayer()) : cloudLayer())}
    {part('few', 0, X, 0, cloudLayer('few'))}
    {bar > 0 && rule(X, bar)}
    {veil > 0 && <div style={{ position: 'absolute', left: 0, right: 0, top: 0, height: 900, opacity: veil, background: `linear-gradient(${C.tt} 55%, ${C.tt}00)` }} />}
    {part('xray', x1, x2, TOP, <Ground pad="tt">{cloudLayer('xray')}</Ground>)}
    {part('ink', x2, W, TOP, <Ground>{cloudLayer('ink')}</Ground>)}
    {[x1, x2].map((v, i) => v > 1 && v < W - 1 && <React.Fragment key={i}>{rule(v, H - TOP)}</React.Fragment>)}
    {pad === 'tf' && t >= 112.5 && <><Versions t={t} {...assets} /><Name t={t} /></>}
    {t > 100 && t < 105.3 && !moving && <List t={t} />}
    <First t={t} /><Cores t={t} /><Scale t={t} /><Legend t={t} />
    {t < 130.8 && <Texts t={t} cam={cam} cloud={cloud} />}
    {moving?.over && <div style={{ position: 'absolute', inset: 0, clipPath: clip }}><Ground pad={moving.pad}>{moving.a === 111.6 && t > 111.75 && <Versions t={t} {...assets} />}</Ground></div>}
    {t >= 130.45 && <Logos t={t} />}
  </Ground>;
};
