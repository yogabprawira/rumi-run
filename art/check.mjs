// Fails unless the models from art/make.py fit the game. node art/check.mjs
import { readFileSync, existsSync } from 'node:fs';
const wrong = [], tall = { boy: [1.05, 1.15], girl: [1.05, 1.15], mom: [1.62, 1.68], dad: [1.77, 1.83] };
const bones = (() => { const j = read('library/parts/humanoid/mannequin-m.glb'); return j.skins[0].joints.map(i => j.nodes[i].name) })();
function read(at) { const b = readFileSync(at); return Object.assign(JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12))), { bytes: b.length }) }
const tris = m => m.primitives.reduce((n, p) => n + p.count / 3, 0);
for (const [name, [low, high]] of Object.entries(tall)) {
  const at = `web/assets/${name}.glb`; if (!existsSync(at)) { wrong.push(`${name}: no file`); continue }
  const j = read(at), mats = j.materials.map(m => m.name); let top = -9, foot = 9, n = 0;
  for (const m of j.meshes) for (const p of m.primitives) { const a = j.accessors[p.attributes.POSITION]; top = Math.max(top, a.max[1]); foot = Math.min(foot, a.min[1]); n += j.accessors[p.indices].count / 3; if (p.attributes.WEIGHTS_0 === undefined) wrong.push(`${name}: ${m.name} hangs on no bones`) }
  const has = (j.skins?.[0]?.joints ?? []).map(i => j.nodes[i].name), lost = bones.filter(b => !has.includes(b));
  if (lost.length) wrong.push(`${name}: bones missing: ${lost}`);
  for (const m of ['hair', 'skin', 'top', 'bottom', 'shoes', 'face']) if (!mats.includes(m)) wrong.push(`${name}: no material ${m}`);
  if (n > 15000) wrong.push(`${name}: ${n} triangles`); if (j.bytes > 2e6) wrong.push(`${name}: ${j.bytes} bytes`);
  if (Math.abs(foot) > .03 || top < low - .03 || top > high + .03) wrong.push(`${name}: stands from ${foot.toFixed(2)} to ${top.toFixed(2)} m`);
  console.log(name, `${top.toFixed(2)} m, ${n} triangles, ${(j.bytes / 1024).toFixed(0)} KB, ${mats}`);
}
if (existsSync('web/assets/world.glb')) {
  const j = read('web/assets/world.glb'), names = j.meshes.map(m => m.name);
  for (const n of ['path', 'ground', 'hill', 'cloud', 'puff', 'log', 'snowman', 'balloon', 'star', 'tree', 'pine', 'bush', 'arch']) if (!names.includes(n)) wrong.push(`world: no ${n}`);
  console.log('world', names.join(' '), `${(j.bytes / 1024).toFixed(0)} KB`);
} else wrong.push('world: no file');
if (wrong.length) { console.error(wrong.join('\n')); process.exit(1) } console.log('all good');
