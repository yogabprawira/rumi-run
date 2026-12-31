// The finished picture goes onto the screen, with a breath of glow and slightly softened corners.
@group(0) @binding(0) var pic: texture_2d<f32>;
@group(0) @binding(1) var smooth_: sampler;
struct Whole { @builtin(position) at: vec4f, @location(0) uv: vec2f }
@vertex fn whole(@builtin(vertex_index) i: u32) -> Whole {
  let p = vec2f(f32((i << 1u) & 2u), f32(i & 2u)); var o: Whole;
  o.at = vec4f(p * 2.0 - 1.0, 0.0, 1.0); o.uv = vec2f(p.x, 1.0 - p.y); return o;
}
@fragment fn finish(s: Whole) -> @location(0) vec4f {
  let px = 1.0 / vec2f(textureDimensions(pic));
  var c = textureSampleLevel(pic, smooth_, s.uv, 0.0).rgb; var g = vec3f(0.0);
  for (var i = 0; i < 8; i++) { let a = f32(i) * 0.785398; g += textureSampleLevel(pic, smooth_, s.uv + vec2f(cos(a), sin(a)) * px * 9.0, 0.0).rgb; }
  c += max(g / 8.0 - 0.90, vec3f(0.0)) * 0.25;
  let e = s.uv - 0.5; c *= 1.0 - dot(e, e) * 0.10;
  return vec4f(c, 1.0);
}
