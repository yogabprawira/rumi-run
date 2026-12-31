// Soft pastel look: wrapped light, cool shadows, a bright rim, fog that melts into the sky.
struct Frame {
  see: mat4x4f, unsee: mat4x4f, eye: vec4f, sun: vec4f, // sun.w: seconds
  size: vec4f, blobs: array<vec4f, 32>,                 // size.z: how many blobs; blob: x, z, radius, strength
}
struct Thing { place: mat4x4f, tints: array<vec4f, 5>, more: vec4f } // more: first bone or -1, glow, fade, sway
struct Part { lies: mat4x4f, colour: vec4f, more: vec4f } // more: which tint or -1, bends, is ground, shine
@group(0) @binding(0) var<uniform> f: Frame;
@group(0) @binding(1) var<storage, read> bones: array<mat4x4f>;
@group(1) @binding(0) var<storage, read> things: array<Thing>;
@group(1) @binding(1) var<uniform> part: Part;

struct Seen { @builtin(position) at: vec4f, @location(0) world: vec3f, @location(1) n: vec3f, @location(2) colour: vec3f, @location(3) more: vec4f, @location(4) flat_at: vec3f }

const CURVE = 0.0008; // the world rolls away over the horizon

@vertex fn vs(@builtin(instance_index) i: u32, @location(0) p: vec3f, @location(1) n: vec3f, @location(2) b: vec4u, @location(3) w: vec4f) -> Seen {
  let t = things[i];
  var q = part.lies * vec4f(p, 1.0);
  var m = part.lies * vec4f(n, 0.0);
  if (t.more.x >= 0.0 && part.more.y > 0.5) {
    let k = u32(t.more.x);
    let s = bones[k + b.x] * w.x + bones[k + b.y] * w.y + bones[k + b.z] * w.z + bones[k + b.w] * w.w;
    q = s * vec4f(p, 1.0); m = s * vec4f(n, 0.0);
  }
  if (t.more.w > 0.0) { let s = sin(f.sun.w * 1.6 + t.place[3].z) * t.more.w * q.y; q.x += s; }
  var world = (t.place * vec4f(q.xyz, 1.0)).xyz;
  var o: Seen;
  o.flat_at = world;
  let far = world.z - f.eye.z;
  world.y -= far * far * CURVE;
  o.world = world; o.n = (t.place * vec4f(m.xyz, 0.0)).xyz;
  o.at = f.see * vec4f(world, 1.0);
  var c = part.colour.rgb; if (part.more.x >= 0.0) { c = t.tints[u32(part.more.x)].rgb; }
  o.colour = c; o.more = vec4f(t.more.y, t.more.z, part.more.z, part.more.w);
  return o;
}

fn sky(d: vec3f) -> vec3f {
  let h = clamp(d.y * 1.6 + 0.08, 0.0, 1.0);
  var c = mix(vec3f(0.885, 0.935, 0.985), vec3f(0.56, 0.76, 0.945), pow(h, 0.75));
  let s = max(dot(d, normalize(vec3f(-0.35, 0.34, 1.0))), 0.0);
  return c + vec3f(1.0, 0.93, 0.86) * (pow(s, 24.0) * 0.10 + pow(s, 420.0) * 0.35);
}

@fragment fn fs(s: Seen) -> @location(0) vec4f {
  let n = normalize(s.n); let eye = normalize(f.eye.xyz - s.world); let sun = normalize(f.sun.xyz);
  var c = s.colour;
  var shade = 1.0;
  if (s.more.z > 0.5) {
    for (var i = 0u; i < u32(f.size.z); i++) {
      let b = f.blobs[i]; let d = length((s.flat_at.xz - b.xy) / b.z);
      shade *= 1.0 - b.w * (1.0 - smoothstep(0.35, 1.0, d));
    }
  }
  let light = smoothstep(-0.35, 0.85, dot(n, sun));
  let cool = c * vec3f(0.70, 0.76, 0.93);
  c = mix(cool, c * vec3f(1.0, 0.985, 0.965), light);
  c = mix(c * vec3f(0.60, 0.70, 0.90), c, shade);
  c += vec3f(0.90, 0.95, 1.0) * (0.015 + 0.02 * n.y);
  let rim = pow(1.0 - max(dot(n, eye), 0.0), 3.0) * (1.0 - s.more.z);
  c += vec3f(0.85, 0.93, 1.0) * rim * 0.20;
  c += s.more.w * pow(max(dot(n, normalize(sun + eye)), 0.0), 40.0) * 0.35;
  c = mix(c, vec3f(1.0, 0.97, 0.80), s.more.x);
  let away = length(s.world - f.eye.xyz);
  let fog = 1.0 - exp(-pow(away * 0.0150, 2.0));
  return vec4f(mix(c, sky(-eye), fog), 1.0);
}

struct Whole { @builtin(position) at: vec4f, @location(0) uv: vec2f }
@vertex fn whole(@builtin(vertex_index) i: u32) -> Whole {
  let p = vec2f(f32((i << 1u) & 2u), f32(i & 2u)); var o: Whole;
  o.at = vec4f(p * 2.0 - 1.0, 1.0, 1.0); o.uv = vec2f(p.x, 1.0 - p.y); return o;
}
@fragment fn heaven(s: Whole) -> @location(0) vec4f {
  let q = f.unsee * vec4f(s.uv.x * 2.0 - 1.0, 1.0 - s.uv.y * 2.0, 1.0, 1.0);
  return vec4f(sky(normalize(q.xyz / q.w - f.eye.xyz)), 1.0);
}
