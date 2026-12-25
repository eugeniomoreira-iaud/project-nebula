// Point renderer on the GPU, with three.js: every scene is a branch of one vertex shader.
// One layer: nearest depth; then the points close to it, blended, so that a surface has the mean colour of its points; then ambient
// occlusion from the depth, eye-dome lighting, and nine pixels averaged into one.
// @ts-ignore: three ships no types
import * as THREE from './three/three.module.js';
import { C, rgb } from './theme';
import type { RGB } from './theme';

/** n: points of the film. all: with the SLAM survey of the church after them. nodes: level, place, points, points of the church. */
export type Cloud = { n: number; all: number; nodes: number[][]; metre: number; scale: number; rmse: number };
export type Dot = [number, number, number, number]; // x, y, radius (percent of the symbol) and opacity
export type Cam = { eye: number[]; tgt: number[]; fov: number; dx?: number; dy?: number; ortho?: number; ref?: number }; // ref: distance that sets the strength of the lines of the illustration
/** What a scene asks of the shader. set: its numbers. moves: blocks and how far each one goes. nodes: four numbers per block of level 4. */
export type Look = { scene: Scene; size: number; min?: number; max?: number; edl?: number; n?: number; /** Strength of the ambient occlusion, 1 is normal. */ ao?: number; mode?: 'xray' | 'ink'; ink?: RGB; set?: Partial<Record<Name, number>>; moves?: { id: number; d: number[] }[]; nodes?: Float32Array; /** Azimuth and height of the sun, in degrees. */ sun?: [number, number] };

export const W = 1080, H = 1920;
const SS = 3, w = W * SS, h = H * SS;
const SCENES = ['opening', 'idea', 'copies', 'few', 'octree', 'surveys', 'tools', 'day', 'church'] as const;
type Scene = (typeof SCENES)[number];
const NAMES = ['T', 'soil', 'part', 'e', 'all', 'behind', 'out_', 'stay', 'ghost', 's1', 's2', 'g1', 'g2', 'dim', 'two', 'on', 'turn', 'scale', 'mx', 'my', 'mz',
  'leave', 'cutting', 'pale', 'grow', 'paint', 'plant', 'day', 'wide', 'low'] as const;
type Name = (typeof NAMES)[number];

export function projector(cam: Cam, w = W, h = H) {
  const [ex, ey, ez] = cam.eye;
  let d = [cam.tgt[0] - ex, cam.tgt[1] - ey, cam.tgt[2] - ez];
  const l = Math.hypot(d[0], d[1], d[2]); d = d.map((v) => v / l);
  const m = Math.hypot(d[0], d[1]), r = [d[1] / m, -d[0] / m, 0];
  const up = [r[1] * d[2], -r[0] * d[2], r[0] * d[1] - r[1] * d[0]];
  const f = w / 2 / Math.tan((cam.fov * Math.PI) / 360), q = w / W;
  const cx = w / 2 + (cam.dx ?? 0) * q, cy = h / 2 + (cam.dy ?? 0) * q;
  return { ex, ey, ez, d, r, up, f, cx, cy, far: l };
}
export function project(cam: Cam, p: number[]) {
  const c = projector(cam), a = p[0] - c.ex, b = p[1] - c.ey, e = p[2] - c.ez;
  const v = a * c.d[0] + b * c.d[1] + e * c.d[2], k = c.f / Math.max(v, 0.05);
  return [c.cx + k * (a * c.r[0] + b * c.r[1]), c.cy - k * (a * c.up[0] + b * c.up[1] + e * c.up[2]), v];
}

// ---------------------------------------------------------------- shaders
const vec = (c: ArrayLike<number>) => `vec3(${Array.from(c).map((v) => v.toFixed(4)).join()})`;
const COLORS = Object.entries({ LIGHT: rgb(C.cr), DARK: rgb(C.tt), MID: rgb(C.tf), RED: rgb(C.fe), TEAL: rgb(C.tq), SAND: rgb(C.ar), APRICOT: rgb(C.da), PALE: [196, 186, 160], BONE: [240, 235, 214] }).map(([n, c]) => `const vec3 ${n} = ${vec(c)};`).join('\n');
const HEAD = `precision highp float; precision highp int;
in vec3 position; in vec4 col;
uniform vec3 lo, step_, sunD, sunR, sunU;
const float N = 3000.0, CELL = 0.0234;
`;
const VERTEX = `${HEAD}
uniform int scene, ids[8]; uniform float pull, main_, all_, F, size, minS, maxS, far; uniform vec3 eye, tgt, D, R, U, moves[8]; uniform vec2 centre;
uniform sampler2D ease, nodes; uniform highp sampler2D shadow;
${NAMES.map((n) => `uniform float ${n};`).join(' ')}
flat out vec3 vCol; flat out vec3 vBox; flat out float vShown;
float shown = 1.0; // a point that fades into the background loses its shading too
${COLORS}
const vec3 LO = vec3(-76.0, -65.0, -2.9), B0 = vec3(-11.0, -1.2, -0.6), B1 = vec3(0.5, 13.0, 8.2);
float sat(float x) { return clamp(x, 0.0, 1.0); }
float luma(vec3 c) { return dot(c, vec3(0.3, 0.59, 0.11)) / 255.0; }
vec3 flat_(vec3 c, vec3 to, float k, float a, float b) { return mix(c, min(vec3(255.0), to * (a + b * luma(c))), k); }
bool fade(inout vec3 c, vec3 bg, float k) { if (k <= 0.02) return false; shown = min(k, 1.0); if (k < 1.0) c += (bg - c) * (1.0 - k); return true; }
vec2 push(vec2 i) { return (floor(i / 2.0) - 0.5) * g1 + (mod(i, 2.0) - 0.5) * g2; }
float change(float x, float z) {
  vec2 a = vec2((x - 1.7) / 1.9, (z - 8.4) / 1.7), b = vec2((x + 6.9) / 2.2, (z - 5.2) / 1.9), c = vec2((x - 5.5) / 2.6, (z - 2.0) / 2.0);
  return exp(-dot(a, a)) - 0.9 * exp(-dot(b, b)) + 0.25 * exp(-dot(c, c));
}
float lit(vec3 p) { // light of the sun, 0 to 1, from the map that CASTER draws, with a soft edge
  vec3 q = p - vec3(0.0, 12.0, 6.0); float d = 0.5 - (dot(q, sunD) + 0.28) / 1000.0, sum = 0.0;
  ivec2 g = ivec2(floor(vec2(dot(q, sunR), dot(q, sunU)) / CELL + N / 2.0));
  if (g.x < 7 || g.y < 7 || g.x > int(N) - 8 || g.y > int(N) - 8) return 1.0;
  for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) sum += step(d, texelFetch(shadow, g + 2 * ivec2(x, y), 0).r);
  return sum / 25.0;
}
/** Changes one point. False leaves it out. */
bool look(inout vec3 p, inout vec3 c, inout float s, int k, bool b, bool scan, float u) {
  float v = fract(u * 7919.37); int kind = k & 7;
  if (scene == ${SCENES.indexOf('church')}) return b;
  if (scene == ${SCENES.indexOf('few')}) return b ? u <= 0.0052 : fade(c, DARK, soil);
  if (scene == ${SCENES.indexOf('idea')}) { if (!b) return fade(c, DARK, soil); c = flat_(c, TEAL, ghost, 0.32, 0.6); return true; }
  if (scene == ${SCENES.indexOf('copies')}) {
    if (!b) return false;
    ivec3 q = clamp(ivec3(floor((p - LO) / 8.0)), 0, 15); int id = (q.x << 8) | (q.y << 4) | q.z;
    for (int i = 0; i < 8; i++) if (ids[i] == id) { p += moves[i]; return true; }
    return false;
  }
  if (scene == ${SCENES.indexOf('opening')}) {
    if (!b && !fade(c, DARK, soil)) return false;
    if (T < 6.8) {
      // the points come from outside the picture on a spiral around the church: the ground first, the top of the tower last
      if (u > part) return false;
      float x = sat((T - 0.15 - 3.0 * (0.6 * sat(p.z / 21.0) + 0.18 * sat(length(p.xy - vec2(0.0, 6.0)) / 50.0) + 0.22 * v)) / 3.0), q = 1.0 - texelFetch(ease, ivec2(int(floor(1000.0 * x + 0.5)), 0), 0).r;
      if (q > 0.0005) {
        vec3 X = p - tgt; float j = fract(u * 104729.7), g = dot(X, R), e2 = dot(X, U), a = 2.9 * q, l = max(length(vec2(g, e2)), 1e-6);
        float r = 1.0 + q * (44.0 + 14.0 * j) * max(1.0 + dot(X, D) / far, 0.3) / l, G = g * r, E = e2 * r;
        p += R * (G * cos(a) - E * sin(a) - g) + U * (G * sin(a) + E * cos(a) - e2);
        c += (DARK - c) * 0.3 * q;
      }
    } else if (e < 0.999) {
      // near the façade the gaps between the points open, as they do in a real scan
      if (b && p.y > behind) return false;
      vec3 d = p - eye; if (u > max(clamp(dot(d, d) / 81.0 * (0.3 + 1.2 * e), 0.05, 1.0), all)) return false;
    } else if (out_ > 0.0 && stay > 0.0 && b) {
      float d = length(max(max(B0 - p, p - B1), 0.0)); if (d > 0.02) c = flat_(c, APRICOT, sat((out_ - d) / 2.5) * stay, 0.35, 0.75);
    }
    return true;
  }
  if (scene == ${SCENES.indexOf('octree')}) {
    if (!b && soil <= v * 1.01) return false;
    vec3 q = clamp(floor((p - LO) / 8.0), 0.0, 15.0);
    if (dim > 0.0) {
      int id = (int(q.x) << 8) | (int(q.y) << 4) | int(q.z); vec4 n = texelFetch(nodes, ivec2(id & 63, id >> 6), 0); // seen, level, fill
      float l = luma(c), show = mix(1.0, mix(0.4, float(k >> 5) <= n.y ? 1.0 : 0.0, n.x), dim);
      if (T > 52.0 && n.z > 0.0 && b) {
        float a = (p.z - LO.z) / 8.0 - q.z;
        if (a > n.z) { if (v > 0.4) return false; c = MID + vec3(40.0, 40.0, 36.0) * l; }
        else if (a > n.z - 0.035 && n.z < 1.0) c = APRICOT;
      } else {
        if (v > show) return false;
        c = mix(c, MID * 0.86 + vec3(44.0, 44.0, 40.0) * l, dim * (1.0 - n.x));
        c = flat_(c, n.y > 6.5 ? LIGHT : n.y > 5.5 ? APRICOT : TEAL, n.x * dim, 0.5, 0.62);
        s = mix(1.0, n.y > 6.5 ? 1.0 : n.y > 5.5 ? 1.5 : 2.2, n.x * dim) * (b ? 1.0 : 1.5);
      }
    }
    p.xy += push(q.xy - 8.0) + (floor(q.xy / 8.0) - 1.0) * s1 + (floor(q.xy / 4.0) - 2.0) * s2; p.z += push(q.zz).x + 0.5 * (g1 + g2);
    return true;
  }
  if (scene == ${SCENES.indexOf('surveys')}) {
    bool slam = (k & 16) != 0;
    if (!b || (scan ? v >= two : slam && v < two)) return false;
    if (two > 0.0) {
      c = flat_(c, slam ? TEAL : MID, two, 0.5, 0.62);
      if (slam) p.z -= 6.0 * on;
      else { vec2 q = (p.xy - vec2(0.0, 14.0)) * scale; p = vec3(q.x * cos(turn) - q.y * sin(turn) + mx, 14.0 + q.x * sin(turn) + q.y * cos(turn) + my, p.z * scale + 20.0 * on + mz); }
    }
    return true;
  }
  if (scene == ${SCENES.indexOf('tools')}) {
    if (!b) { c = flat_(c, kind == 0 ? SAND : kind == 2 ? MID : kind == 6 ? PALE : RED, 1.0, kind == 2 ? 0.45 : 0.6, 0.6); s = kind > 0 ? 1.2 : 1.6; return fade(c, LIGHT, kind == 2 ? plant : soil); }
    if (cutting > 0.0) {
      // the near half slides away and thins out
      float X = max(leave, 0.4);
      if (p.x > X) { float q = sat((p.x - leave) / 7.0); if (v < q * 1.3 - 0.2 || q >= 1.0) return false; p.x += 6.0 * q * q; }
      else if (p.x > X - 0.18) { c = RED; s = 1.5; }
    }
    float g = 0.5 + 0.6 * luma(c);
    c = flat_(c, RED, paint, 0.6, 0.6);
    if (pale > 0.0) {
      vec3 to = PALE;
      if (p.y < 0.45) { float a = change(p.x, p.z) * grow, m = abs(a); to = mix(mix(BONE, a > 0.0 ? APRICOT : TEAL, smoothstep(0.03, 0.4, m)), a > 0.0 ? RED : MID, smoothstep(0.4, 0.85, m)); p.y -= 1.1 * a * pale; }
      c = min(vec3(255.0), mix(c, to * g, pale));
    }
    return true;
  }
  float ground = b ? 1.0 : abs(p.x) < 30.0 && p.y > -22.0 && p.y < 34.0 ? soil : p.y < -36.0 ? 0.0 : wide; // the site ends there: only loose trees beyond
  if (ground <= 0.02) return false;
  c = min(vec3(255.0), c * mix(vec3(1.0), mix(vec3(0.5, 0.52, 0.6), vec3(1.1, 1.06, 0.97), lit(p)), day));
  if (!b) { s = low; fade(c, LIGHT, ground); }
  return true;
}
void main() {
  vec3 p = lo + position * step_, c = col.rgb; int k = int(col.a); float i = float(gl_VertexID), s = 1.0; bool scan = i >= main_;
  bool ok = look(p, c, s, k, (k & 8) != 0, scan, scan ? (i - main_) / (all_ - main_) : i / main_);
  vec3 a = p - eye; float v = dot(a, D);
  gl_Position = vec4(2.0, 2.0, 2.0, 1.0); gl_PointSize = 1.0; vCol = vec3(0.0); vBox = vec3(0.0); vShown = 0.0;
  if (!ok || v < 0.2) return;
  float z = F / v, t = clamp(size * s * z, minS, maxS), m = max(1.0, floor(t + 0.5));
  vec2 at = floor(vec2(centre.x + z * dot(a, R), centre.y - z * dot(a, U)) - t / 2.0 + 0.5);
  gl_Position = vec4((at.x + m / 2.0) / ${w}.0 * 2.0 - 1.0, 1.0 - (at.y + m / 2.0) / ${h}.0 * 2.0, (v - pull) / 500.0 - 1.0, 1.0);
  gl_PointSize = m; vCol = c / 255.0; vBox = vec3(at, m); vShown = shown;
}`;
/** Big points are round. mean: weighted colour, added up. soft: the X-ray, which adds up without depth. */
const fragment = (kind: 'depth' | 'mean' | 'soft') => `precision highp float; flat in vec3 vCol; flat in vec3 vBox; flat in float vShown; layout(location = 0) out vec4 o; ${kind === 'mean' ? 'layout(location = 1) out vec4 o2;' : ''}
void main() {
  float m = vBox.z; vec2 d = floor(vec2(gl_FragCoord.x, ${h}.0 - gl_FragCoord.y)) - vBox.xy - (m - 1.0) / 2.0;
  if (m > 3.0 && dot(d, d) > m * m / 4.0 + 0.3) discard;
  ${{ depth: 'o = vec4(1.0);', mean: 'float k = exp(-dot(d, d) / (m * m) * 8.0); o = vec4(vCol * k, k); o2 = vec4(vShown * k);', soft: 'o = vec4(exp(-dot(d, d) / (m * m) * 5.0), 0.0, 0.0, 1.0);' }[kind]}
}`;
const CASTER = `${HEAD}
void main() {
  vec3 q = lo + position * step_ - vec3(0.0, 12.0, 6.0); vec2 g = floor(vec2(dot(q, sunR), dot(q, sunU)) / CELL + N / 2.0);
  gl_PointSize = 3.0; gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
  if ((int(col.a) & 15) == 0 || g.x < 1.0 || g.y < 1.0 || g.x > N - 2.0 || g.y > N - 2.0) return; // the ground itself throws no shadow
  gl_Position = vec4((g + 0.5) / N * 2.0 - 1.0, -dot(q, sunD) / 500.0, 1.0);
}`;
const each9 = (body: string) => `for (int y = 0; y < ${SS}; y++) for (int x = 0; x < ${SS}; x++) { ${body} }`;
/** Eye-dome lighting: a point is darker the further it lies behind its neighbours, on a log scale and with a limit. Then the ambient occlusion, and nine pixels become one. */
const FINISH = `uniform sampler2D a, occ, fade; uniform highp sampler2D d; uniform float edl, ao;
float L(ivec2 p) { return log2(texelFetch(d, p, 0).r * 1000.0); }
void main() {
  ivec2 q = ivec2(gl_FragCoord.xy), base = q * ${SS}; vec4 sum = vec4(0.0); float seen = 0.0, dark = ao > 0.0 ? ao * (1.0 - texelFetch(occ, q, 0).r) : 0.0;
  ${each9(`ivec2 p = base + ivec2(x, y); vec4 c = texelFetch(a, p, 0); if (c.a == 0.0) continue; c.rgb /= c.a; float f = texelFetch(fade, p, 0).r / c.a; seen += f;
    if (edl > 0.0 && p.x >= ${SS} && p.y >= ${SS} && p.x < ${w - SS} && p.y < ${h - SS}) {
      float at = L(p), e = 0.0;
      for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) if (i != 0 || j != 0) e += clamp(at - L(p + ${SS} * ivec2(i, j)), 0.0, 0.06);
      c.rgb *= exp(-e * edl * 0.125 * f);
    }
    sum += vec4(min(c.rgb, 1.0), 1.0);`)}
  sum.rgb *= mix(vec3(1.0), vec3(0.03, 0.05, 0.09), dark * seen / max(sum.a, 1.0)); // shade is a little blue, as under the sky
  o = sum / ${SS * SS}.0;
}`;
const XRAY = `uniform sampler2D a; uniform vec3 ink;
void main() {
  ivec2 p = ivec2(gl_FragCoord.xy) * ${SS}; float s = 0.0;
  ${each9('s += pow(1.0 - exp(-texelFetch(a, p + ivec2(x, y), 0).r / 75.0), 0.85);')}
  o = vec4(ink / 255.0, 1.0) * s / ${SS * SS}.0;
}`;
// depth and light of each pixel, then a 5 x 5 median against stray points: for the occlusion and for the illustration
const FLATTEN = `uniform sampler2D a; uniform highp sampler2D d; uniform float ref;
void main() { ivec2 p = ivec2(gl_FragCoord.xy) * ${SS} + ${SS >> 1}; vec4 c = texelFetch(a, p, 0); o = c.a == 0.0 ? vec4(ref * 2.0, 255.0, 0.0, 1.0) : vec4(texelFetch(d, p, 0).r * 1000.0, dot(c.rgb / c.a, vec3(0.3, 0.59, 0.11)) * 255.0, 0.0, 1.0); }`;
/** Smooths a surface without mixing it with what lies behind. */
const SMOOTH = `uniform sampler2D a;
void main() {
  ivec2 p = ivec2(gl_FragCoord.xy); float z = texelFetch(a, p, 0).r, s = 0.0, n = 0.0;
  for (int y = -3; y <= 3; y++) for (int x = -3; x <= 3; x++) { float v = texelFetch(a, clamp(p + ivec2(x, y), ivec2(0), ivec2(${W - 1}, ${H - 1})), 0).r, k = exp(-float(x * x + y * y) / 6.0) * max(0.0, 1.0 - abs(v - z) / (0.25 + 0.004 * z)); s += v * k; n += k; }
  o = vec4(s / n, 0.0, 0.0, 1.0);
}`;
/** Ambient occlusion: in 12 directions, how far the surroundings close the view above a point. Both sides of a flat surface add up to a half turn, whatever its slope, so no normals are needed. */
const OCCLUSION = `uniform sampler2D a; uniform vec3 lens; // f, centre
const float REACH = 5.0, PI = 3.14159265;
vec3 at(vec2 p) { float z = texelFetch(a, ivec2(p), 0).r; return vec3((p - lens.yz) / lens.x * z, z); }
void main() {
  vec2 p = floor(gl_FragCoord.xy); vec3 P = at(p), V = -normalize(P); if (P.z > 900.0) { o = vec4(1.0); return; }
  float far = clamp(REACH * lens.x / P.z, 12.0, 420.0), sum = 0.0; ivec2 q = ivec2(p) & 3; float turn = float((q.x * 4 + q.y * 7 + (q.x ^ q.y) * 5) & 15) / 16.0;
  for (int i = 0; i < 12; i++) {
    float t = (float(i) + turn) * PI / 12.0; vec2 dir = vec2(cos(t), sin(t)); vec2 open = vec2(-1.0), low = vec2(-1.0);
    for (int side = 0; side < 2; side++) {
      float best = -2.0;
      for (int k = 1; k <= 14; k++) {
        float r = float(k) / 14.0; vec2 s = p + (side == 0 ? dir : -dir) * max(far * r * r, float(k) * 1.5 + 1.0);
        if (s.x < 0.0 || s.y < 0.0 || s.x >= ${W}.0 || s.y >= ${H}.0) break;
        vec3 d = at(s) - P; float l = length(d); if (l > REACH) continue;
        float c = dot(d, V) / l; if (k <= 3) low[side] = low[side] < -0.99 ? c : max(low[side], c);
        best = max(best, mix(c, max(low[side], -0.99), smoothstep(0.35, 1.0, l / REACH)));
      }
      open[side] = best;
    }
    if (open.x < -1.5 && open.y < -1.5) continue;
    if (open.x < -1.5) open.x = -open.y; if (open.y < -1.5) open.y = -open.x; // an edge with nothing beyond stays open
    sum += max(0.0, 1.0 - (acos(clamp(open.x, -1.0, 1.0)) + acos(clamp(open.y, -1.0, 1.0))) / PI - 0.05);
  }
  o = vec4(clamp(1.0 - 1.5 * sum / 12.0, 0.0, 1.0), P.z, 0.0, 1.0);
}`;
const CALM = `uniform sampler2D a;
void main() {
  ivec2 p = ivec2(gl_FragCoord.xy); vec2 c = texelFetch(a, p, 0).rg; float s = 0.0, n = 0.0;
  for (int y = -4; y <= 3; y++) for (int x = -4; x <= 3; x++) { vec2 v = texelFetch(a, clamp(p + ivec2(x, y), ivec2(0), ivec2(${W - 1}, ${H - 1})), 0).rg; float k = max(0.0, 1.0 - abs(v.g - c.g) / (0.3 + 0.006 * c.g)); s += v.r * k; n += k; }
  o = vec4(n > 0.0 ? s / n : c.r, 0.0, 0.0, 1.0);
}`;
const MEDIAN = `uniform sampler2D a;
void main() {
  ivec2 p = ivec2(gl_FragCoord.xy); vec2 v[25]; o = texelFetch(a, p, 0);
  if (p.x < 2 || p.y < 2 || p.x >= ${W - 2} || p.y >= ${H - 2}) return;
  for (int i = 0; i < 25; i++) v[i] = texelFetch(a, p + ivec2(i % 5 - 2, i / 5 - 2), 0).rg;
  for (int i = 0; i < 25; i++) { vec2 less = vec2(0.0), same = vec2(0.0); for (int j = 0; j < 25; j++) { less += vec2(lessThan(v[j], v[i])); same += vec2(lessThanEqual(v[j], v[i])); }
    if (less.x <= 12.0 && same.x > 12.0) o.r = v[i].x; if (less.y <= 12.0 && same.y > 12.0) o.g = v[i].y; }
}`;
// the illustration keeps the lines, from edges in depth and in colour, and a light wash of occlusion
const INK = `uniform sampler2D a, occ; uniform float ref; uniform vec3 ink;
#define A(x, y) texelFetch(a, p + ivec2(x, y), 0).rg
void main() {
  ivec2 p = ivec2(gl_FragCoord.xy); o = vec4(1.0); if (p.x < 1 || p.y < 1 || p.x >= ${W - 1} || p.y >= ${H - 1}) return;
  vec2 a1 = A(-1, -1), a2 = A(0, -1), a3 = A(1, -1), b1 = A(-1, 0), b2 = A(0, 0), b3 = A(1, 0), c1 = A(-1, 1), c2 = A(0, 1), c3 = A(1, 1);
  float bend = abs(a1.x + a3.x + c1.x + c3.x - 4.0 * b2.x) * 2.0 * 47.0 / ref;
  vec2 s = vec2(a3.y + 2.0 * b3.y + c3.y - a1.y - 2.0 * b1.y - c1.y, c1.y + 2.0 * c2.y + c3.y - a1.y - 2.0 * a2.y - a3.y);
  o.rgb = mix(vec3(b2.x < ref * 1.9 ? mix(1.0, texelFetch(occ, p, 0).r, 0.45) : 1.0), ink / 255.0, min(1.0, clamp((bend - 0.25) / 0.8, 0.0, 1.0) + 0.9 * clamp(length(s) / 330.0 - 0.25, 0.0, 1.0)));
}`;

// ---------------------------------------------------------------- three.js, once per browser tab
let gpu: ReturnType<typeof setup> | null = null;
function setup(meta: any, buf: ArrayBuffer, ease: Float32Array) {
  const renderer = new THREE.WebGLRenderer({ antialias: false, alpha: true, premultipliedAlpha: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
  const gl = renderer.getContext(), info = gl.getExtension('WEBGL_debug_renderer_info'), name = info ? String(gl.getParameter(info.UNMASKED_RENDERER_WEBGL)) : 'unknown';
  console.log('GPU', name);
  if (/swiftshader|llvmpipe|basic render/i.test(name)) throw new Error(`No graphics card in this browser (${name}): render with --gl=angle`);
  if (!gl.getExtension('EXT_color_buffer_float') || !gl.getExtension('EXT_float_blend')) throw new Error('This graphics card cannot add up float pixels');
  renderer.setSize(W, H, false); renderer.autoClear = false;
  const n = meta.n as number, a = new Uint16Array(buf), b = new Uint8Array(buf), pack = new ArrayBuffer(n * 12), p = new Uint16Array(pack), q = new Uint8Array(pack); // 10 bytes per point in the file, 12 on the card
  for (let i = 0; i < n; i++) { p[i * 6] = a[i * 5]; p[i * 6 + 1] = a[i * 5 + 1]; p[i * 6 + 2] = a[i * 5 + 2]; for (let k = 0; k < 4; k++) q[i * 12 + 8 + k] = b[i * 10 + 6 + k]; }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(p, 6), 3, 0));
  geo.setAttribute('col', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(q, 12), 4, 8));
  const data = (v: Float32Array, x: number, y: number, f: any) => { const t = new THREE.DataTexture(v, x, y, f, THREE.FloatType); t.needsUpdate = true; return t; };
  const v3 = (v: number[] = [0, 0, 0]) => ({ value: new THREE.Vector3(...v) }), num = () => ({ value: 0 });
  const u: Record<string, { value: any }> = {
    lo: v3(meta.lo), step_: v3(meta.hi.map((v: number, i: number) => (v - meta.lo[i]) / 65535)), main_: { value: meta.main }, all_: { value: n }, scene: num(), F: num(), pull: num(), size: num(), minS: num(), maxS: num(), far: num(),
    eye: v3(), tgt: v3(), D: v3(), R: v3(), U: v3(), centre: { value: new THREE.Vector2() }, ids: { value: new Int32Array(8) }, moves: { value: Array.from({ length: 8 }, () => new THREE.Vector3()) },
    ease: { value: data(ease, 1001, 1, THREE.RedFormat) }, nodes: { value: data(new Float32Array(16384), 64, 64, THREE.RGBAFormat) }, shadow: { value: null }, sunD: v3(), sunR: v3(), sunU: v3(),
    ...Object.fromEntries(NAMES.map((n) => [n, num()])),
  };
  const raw = (vertexShader: string, fragmentShader: string, more = {}, uniforms = u) => new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, uniforms, vertexShader, fragmentShader, depthFunc: THREE.LessDepth, ...more });
  const add = { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, depthTest: false, depthWrite: false, transparent: true };
  const mat = { depth: raw(VERTEX, fragment('depth'), { colorWrite: false }), mean: raw(VERTEX, fragment('mean'), { ...add, depthTest: true, depthFunc: THREE.LessEqualDepth }), soft: raw(VERTEX, fragment('soft'), add), caster: raw(CASTER, 'precision highp float; out vec4 o; void main() { o = vec4(1.0); }', { colorWrite: false }) };
  const cloud = new THREE.Points(geo, mat.depth), scene = new THREE.Scene(), cam = new THREE.Camera(); cloud.frustumCulled = false; scene.add(cloud);
  const target = (x: number, y: number, more: any = {}) => new THREE.WebGLRenderTarget(x, y, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthBuffer: false, ...more });
  const deep = (x: number, y: number, more = {}) => target(x, y, { depthBuffer: true, depthTexture: new THREE.DepthTexture(x, y, THREE.FloatType), ...more });
  const rt = deep(w, h, { type: THREE.HalfFloatType, count: 2 }), sun = deep(3000, 3000), sum = target(w, h, { type: THREE.FloatType, format: THREE.RedFormat }), [f1, f2, f3] = [0, 0, 0].map(() => target(W, H, { type: THREE.FloatType, format: THREE.RGFormat }));
  const tri = new THREE.BufferGeometry(); tri.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
  /** A full picture pass: reads tex, writes to. */
  const pass = (code: string) => {
    const own: Record<string, { value: any }> = { a: { value: null }, d: { value: null }, occ: { value: null }, fade: { value: null }, edl: num(), ao: num(), ref: num(), ink: v3(), lens: v3() };
    const m = new THREE.Mesh(tri, raw('in vec3 position; void main() { gl_Position = vec4(position, 1.0); }', `precision highp float; precision highp int; out vec4 o;\n${code}`, { depthTest: false, depthWrite: false }, own)), s = new THREE.Scene(); m.frustumCulled = false; s.add(m);
    return (to: any, set: Record<string, any>) => { for (const k in set) { if (Array.isArray(set[k])) own[k].value.set(...set[k]); else own[k].value = set[k]; } renderer.setRenderTarget(to); renderer.setClearColor(0, 0); renderer.clear(); renderer.render(s, cam); };
  };
  const passes = { finish: pass(FINISH), xray: pass(XRAY), flatten: pass(FLATTEN), median: pass(MEDIAN), smooth: pass(SMOOTH), occlusion: pass(OCCLUSION), calm: pass(CALM), ink: pass(INK) };
  /** The chosen points, drawn with one of the materials. */
  const splat = (to: any, material: any, n: number, clear = true) => { geo.setDrawRange(0, n); cloud.material = material; renderer.setRenderTarget(to); if (clear) { renderer.setClearColor(0, 0); renderer.clear(); } renderer.render(scene, cam); };
  return { renderer, u, mat, rt, sun, sum, f1, f2, f3, splat, sunKey: '', ...passes };
}

/** Shadows of a sun at azimuth az and height el (degrees). */
function shine(g: NonNullable<typeof gpu>, az: number, el: number, n: number) {
  const key = `${az} ${el}`; if (key === g.sunKey) return; g.sunKey = key;
  const a = (az * Math.PI) / 180, e = (el * Math.PI) / 180, u = g.u;
  u.sunD.value.set(Math.cos(a) * Math.cos(e), Math.sin(a) * Math.cos(e), Math.sin(e)); u.sunR.value.set(-Math.sin(a), Math.cos(a), 0); u.sunU.value.set(-Math.cos(a) * Math.sin(e), -Math.sin(a) * Math.sin(e), Math.cos(e));
  u.shadow.value = null; g.splat(g.sun, g.mat.caster, n); u.shadow.value = g.sun.depthTexture;
}

/** Draw the cloud over ctx. size is the point size in scene units, edl the strength of the edge shading (9 is normal). */
export function draw(ctx: CanvasRenderingContext2D, cloud: Cloud, cam: Cam, o: Look) {
  const g = gpu!, u = g.u, q = projector(cam, w, h), n = Math.min(o.n ?? cloud.n, cloud.all);
  if (o.sun) shine(g, o.sun[0], o.sun[1], cloud.n);
  for (const k of NAMES) u[k].value = o.set?.[k] ?? 0;
  u.scene.value = SCENES.indexOf(o.scene); u.size.value = o.size; u.minS.value = (o.min ?? 1) * SS; u.maxS.value = (o.max ?? 14) * SS;
  u.eye.value.set(...cam.eye); u.tgt.value.set(...cam.tgt); u.D.value.set(...q.d); u.R.value.set(...q.r); u.U.value.set(...q.up); u.F.value = q.f; u.centre.value.set(q.cx, q.cy); u.far.value = q.far;
  u.ids.value.fill(-1); o.moves?.forEach((m, i) => { u.ids.value[i] = m.id; u.moves.value[i].set(...m.d); });
  if (o.nodes) { u.nodes.value.image.data.set(o.nodes); u.nodes.value.needsUpdate = true; }
  u.pull.value = 0;
  if (o.mode === 'xray') { g.splat(g.sum, g.mat.soft, n); g.xray(null, { a: g.sum.texture, ink: o.ink }); }
  else {
    g.splat(g.rt, g.mat.depth, n); u.pull.value = 0.06; g.splat(g.rt, g.mat.mean, n, false); // points up to 0.06 behind the nearest one belong to its surface
    const a = g.rt.texture, d = g.rt.depthTexture, ao = o.ao ?? 1;
    if (ao > 0) {
      g.flatten(g.f1, { a, d, ref: 500 }); g.median(g.f2, { a: g.f1.texture }); g.smooth(g.f1, { a: g.f2.texture });
      g.occlusion(g.f2, { a: g.f1.texture, lens: [q.f / SS, q.cx / SS, H - q.cy / SS] }); g.calm(g.f3, { a: g.f2.texture });
    }
    if (o.mode === 'ink') { const ref = cam.ref ?? 47; g.flatten(g.f1, { a, d, ref }); g.median(g.f2, { a: g.f1.texture }); g.ink(null, { a: g.f2.texture, occ: g.f3.texture, ref, ink: o.ink }); }
    else g.finish(null, { a, d, fade: g.rt.textures[1], occ: g.f3.texture, edl: o.edl ?? 0, ao });
  }
  ctx.drawImage(g.renderer.domElement, 0, 0, W, H);
}

export async function load(url: (f: string) => string, ease: (x: number) => number): Promise<{ cloud: Cloud; dots: Dot[]; pair: number[] }> {
  const meta = await (await fetch(url('data.json'))).json();
  gpu ??= setup(meta, await (await fetch(url('cloud.bin'))).arrayBuffer(), Float32Array.from({ length: 1001 }, (_, i) => ease(i / 1000)));
  return { cloud: { n: meta.main, all: meta.n, nodes: meta.nodes, metre: meta.metre, scale: meta.scale, rmse: meta.rmse }, dots: meta.dots, pair: meta.pair };
}
