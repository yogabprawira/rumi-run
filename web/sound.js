// Music, effects and the big sister. She says one thing at a time; the music makes room for her.
export const loud = { voice: 1, music: .5, effects: .6 };
let ctx, music, effects, voice, clips = [], now = null; const heard = new Map();
const get = at => { if (!heard.has(at)) heard.set(at, fetch(at).then(r => { if (!r.ok) throw Error(at); return r.arrayBuffer() }).then(b => ctx.decodeAudioData(b)).catch(() => (heard.delete(at), null))); return heard.get(at) };
const play = (buffer, into, loop = false) => { const s = new AudioBufferSourceNode(ctx, { buffer, loop }); s.connect(into); s.start(); return s };

/// Has to be called from a click: Chrome lets no page make noise before one.
export async function openSound() {
  if (ctx) return ctx.resume();
  ctx = new AudioContext(); [music, effects, voice] = [0, 0, 0].map(() => { const g = ctx.createGain(); g.connect(ctx.destination); return g }); setLoud();
  document.addEventListener('visibilitychange', () => document.hidden ? ctx.suspend() : ctx.resume());
  get('assets/music.wav').then(b => b && play(b, music, true)); for (const e of ['jump', 'star', 'bump', 'tick', 'finish']) get(`assets/${e}.wav`);
}
export function setLoud() { if (!ctx) return; voice.gain.value = loud.voice; effects.gain.value = loud.effects; music.gain.setTargetAtTime(loud.music * (now?.sound ? .35 : 1), ctx.currentTime, .12) }
export async function effect(name) { if (ctx) { const b = await get(`assets/${name}.wav`); if (b) play(b, effects) } }
export function useClips(all) { clips = all; for (const c of all) if (c.file) get(c.file) }

const showing = document.querySelector('#words');
/// Stops her in the middle of a line.
export const hush = () => { const was = now; now = null; if (was) { was.sound?.stop(); clearTimeout(was.timer); showing.hidden = true; setLoud() } };
/// Says a line for `cue`. What is urgent interrupts; praise waits for nobody and is dropped when she is already talking.
export async function say(cue, player = -1, urgent = false) {
  if (now && !urgent) return;
  const fit = clips.filter(c => c.cue == cue && (c.player < 0 || c.player == player)); if (!fit.length) return;
  const made = fit.filter(c => c.file), c = (made.length ? made : fit)[Math.floor(Math.random() * (made.length || fit.length))];
  hush(); const mine = now = {}, buffer = c.file && ctx ? await get(c.file) : null; if (now !== mine) return;
  const over = () => { if (now === mine) { now = null; showing.hidden = true; setLoud() } };
  if (buffer) { mine.sound = play(buffer, voice); mine.sound.onended = over; setLoud() }
  else { showing.textContent = c.words; showing.hidden = false; mine.timer = setTimeout(over, 2200) }
}
