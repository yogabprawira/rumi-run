// The page around the game: who plays, the check, the cues, the end, the panel for grown-ups. The game itself is game/main.blood.
import { start } from './vendor/bloodlathe/page.mjs';
import { startCamera, stopCamera, latest, cameras, video, tracking } from './camera.js';
import { openSound, setLoud, effect, say, hush, useClips, loud } from './sound.js';
const $ = s => document.querySelector(s), make = (tag, o = {}, ...kids) => { const x = Object.assign(document.createElement(tag), o); x.append(...kids); return x };
const film = new URLSearchParams(location.search).has('film');

// ---------- what is remembered
const HAIR = ['#73523f', '#3a2a28', '#b98352', '#f0d28a', '#c9724f', '#c9d2e0'], SKIN = ['#fbd4ba', '#f0bf9b', '#d69c73', '#a86f4c', '#74492f'], SHIRT = ['#8cbff2', '#f9c2d6', '#ccc7f7', '#b2e0db', '#fbe3a1', '#ffffff'];
const CAST = [['Boy', '#6b8ccc', '#f7faff'], ['Girl', '#f7faff', '#b8d6fa'], ['Mom', '#809ed6', '#f7faff'], ['Dad', '#6680b3', '#e6edfa']]; // trousers and shoes stay as they are
const START = { n: 1, players: [{ name: '', who: 0, hair: 0, skin: 0, shirt: 0 }, { name: '', who: 3, hair: 1, skin: 1, shirt: 3 }], jump: .22, run: .08, step: .7, voice: 1, music: .5, effects: .6, camera: '' };
let mem = structuredClone(START); try { const old = JSON.parse(localStorage.rumi ?? '{}'); if (old.players?.length == 2) mem = { ...mem, ...old } } catch { }
const keep = () => { try { localStorage.rumi = JSON.stringify(mem) } catch { } Object.assign(loud, { voice: mem.voice, music: mem.music, effects: mem.effects }); setLoud() }; keep();

// ---------- the menu
const face = (who, p) => { // a little portrait in the chosen colors
  const long = who == 1 || who == 2, h = HAIR[p.hair], s = SKIN[p.skin];
  return `<svg viewBox="0 0 60 60" aria-hidden="true">${long ? `<path d="M12 28a18 18 0 0 1 36 0v18q-4 5-9 3H21q-5 2-9-3z" fill="${h}"/>` : ''}<path d="M14 60q0-13 16-13t16 13z" fill="${SHIRT[p.shirt]}" stroke="#c3dcf3"/><circle cx="30" cy="31" r="14.5" fill="${s}"/><path d="${who == 1 ? 'M14 29a16 16 0 0 1 32 0q-6-7-16-7t-16 7z' : who == 2 ? 'M14 30a16 16 0 0 1 32 0q-3-9-20-10-9 2-12 10z' : 'M14 29q-1-16 16-16t16 16q-4-8-9-8-9 2-15-1-6 2-8 9z'}" fill="${h}"/><circle cx="24.500" cy="33" r="2" fill="#3a3f55"/><circle cx="35.500" cy="33" r="2" fill="#3a3f55"/><path d="M26 38.500q4 3.500 8 0" fill="none" stroke="#b5605f" stroke-width="1.800" stroke-linecap="round"/></svg>` };
function menu() {
  document.querySelectorAll('#how button').forEach(b => { b.setAttribute('aria-pressed', b.dataset.n == mem.n); b.onclick = () => { mem.n = +b.dataset.n; keep(); menu() } });
  $('#players').replaceChildren(...mem.players.slice(0, mem.n).map((p, i) => {
    const name = make('input', { value: p.name, maxLength: 20, placeholder: i ? "Friend's name" : 'Your name', autocomplete: 'off', spellcheck: false, oninput() { p.name = name.value; wrong.hidden = true; keep() } });
    name.setAttribute('aria-label', name.placeholder); const wrong = make('p', { className: 'wrong', textContent: 'Type a name with letters only, please.', hidden: true });
    const who = make('div', { className: 'who' }, ...CAST.map(([label], k) => { const b = make('button', { innerHTML: face(k, p) + label, onclick() { p.who = k; keep(); menu() } }); b.setAttribute('aria-pressed', p.who == k); return b }));
    const dots = (label, key, all) => make('div', { className: 'dots' }, make('span', { textContent: label }), ...all.map((c, k) => { const b = make('button', { onclick() { p[key] = k; keep(); menu() } }); b.style.cssText = `background:${c};--c:${c}`; b.setAttribute('aria-label', `${label} ${k + 1}`); b.setAttribute('aria-pressed', p[key] == k); return b }));
    return make('div', { className: 'player' }, name, wrong, who, dots('Hair', 'hair', HAIR), dots('Skin', 'skin', SKIN), dots('Shirt', 'shirt', SHIRT));
  }));
}
menu();
const show = (...ids) => { $('#cues').lastElementChild.hidden = mem.n < 2; document.querySelectorAll('.screen').forEach(x => { x.hidden = !ids.includes(x.id) }) };

// ---------- starting
let round = 0, rounds = 0, byKeys = false, lesson = 0, screen = 0, busy = false;
const names = () => mem.players.slice(0, mem.n).map(p => p.name.trim());
const named = n => n && [...n].length <= 20 && /^[\p{L}\p{M}' ’-]+$/u.test(n) && /\p{L}/u.test(n);
const why = { no_key: 'No voice key yet, so her words are written on the screen.', bad_key: "ElevenLabs doesn't take the voice key. Her words are written on the screen.", no_credit: 'The ElevenLabs credit is used up. New words are written on the screen.', offline: "ElevenLabs can't be reached. New words are written on the screen.", unsaved: "New clips can't be saved on this laptop. Her words are written on the screen.", server: "The game's own server doesn't answer. Close its window and open play.command again." };
const ask = (who, make) => fetch(make ? '/api/voice/make' : '/api/voice', { method: 'POST', body: JSON.stringify({ names: who, make }) }).then(async r => { if (!r.ok) throw Error(await r.text()); return r.json() });
async function learn() { // the clips for these names; new ones are made one after the other
  // for these names and no others, until the players change
  const who = names(), mine = ++lesson; let all = await ask(who, 0); useClips(all.clips); const first = all.missing; if (!first) return;
  show('learn'); const bar = $('#learn progress'); bar.value = 0;
  const making = (async () => { while (all.missing && !all.problem && mine == lesson) { all = await ask(who, 1); if (mine != lesson) return; useClips(all.clips); bar.value = 1 - all.missing / first } })().catch(() => { all.problem = 'server' });
  await Promise.race([making, new Promise(r => { $('#skip').onclick = r })]); // when skipped the rest is made while they play
  if (all.problem) note(why[all.problem]);
}
let noteTimer; const note = t => { let n = $('#hint') ?? document.body.appendChild(make('p', { id: 'hint', className: 'middle' })); n.style.cssText = 'position:fixed;inset:9vh 0 auto;font-size:.8em;padding:.4em 1em;z-index:3'; n.textContent = t; n.hidden = false; clearTimeout(noteTimer); noteTimer = setTimeout(() => { n.hidden = true }, 7000) };
async function play() {
  if (busy) return;
  const bad = names().findIndex(n => !named(n)); if (bad >= 0) { const c = $('#players').children[bad]; c.querySelector('.wrong').hidden = false; c.querySelector('input').focus(); return }
  busy = true; openSound(); if (!film) document.documentElement.requestFullscreen?.().catch(() => { });
  const camera = byKeys ? null : startCamera(mem.n, mem.camera || undefined).then(() => null, e => e);
  await learn().catch(() => note(why.server));
  if (!byKeys) { show('wait'); $('#wait h2').textContent = 'Waking up the camera…'; const bad = await camera; if (bad) { busy = false; return trouble(bad) } $('#eye').replaceChildren(video); $('#eye').hidden = false; video.play() }
  busy = false; go();
}
const go = () => { round = ++rounds; if (!byKeys) say('ready', -1, true) };
function trouble(e) { if (e.name == 'AbortError') return; round = 0; stopCamera(); $('#eye').hidden = true; $('#why').textContent = { NotAllowedError: 'Chrome is not allowed to use the camera: click the icon left of the address, then allow the camera.', NotFoundError: 'No camera is connected.', NotReadableError: 'Another app is using the camera.' }[e.name] ?? (e.message || e.name || String(e)); show('trouble') }
$('#play').onclick = () => { byKeys = false; play() }; $('#retry').onclick = $('#play').onclick; $('#keys').onclick = () => { byKeys = true; play().then(() => note('Arrows and Space, hold W to run. Second player: J, L and I, hold K to run.')) };
$('#again').onclick = go; const home = () => { round = 0; lesson++; byKeys = false; stopCamera(); $('#eye').hidden = true; told = []; hush(); show('menu') }; $('#change').onclick = home;

// ---------- keys: left right jump run, for each player. A short tap counts, even one between two pictures
const KEYS = { ArrowLeft: 1, ArrowRight: 2, ArrowUp: 4, Space: 4, KeyW: 8, KeyJ: 16, KeyL: 32, KeyI: 64, KeyK: 128 }; let held = 0, tapped = 0;
addEventListener('keydown', e => { if (e.code == 'Escape' && round && !$('#grown').open) return home(); if (!round || !KEYS[e.code] || $('#grown').open) return; if (e.target.tagName != 'BUTTON' || screen != 4) e.preventDefault(); if (!e.repeat) tapped |= KEYS[e.code]; held |= KEYS[e.code] });
addEventListener('keyup', e => { held &= ~(KEYS[e.code] ?? 0) }); addEventListener('blur', () => { held = 0 });

// ---------- the check, the cues and the rest of what is shown over the game
const MAN = 'M50 4a21 21 0 0 1 12 38h6q14 0 17 14l7 34q1 8-6 9t-9-6l-6-24v104q0 9-9 9t-9-9v-46h-6v46q0 9-9 9t-9-9V69l-6 24q-2 7-9 6t-6-9l7-34q3-14 17-14h6a21 21 0 0 1 12-38z';
function check(values) {
  const box = $('#check'); if (box.children.length != mem.n) box.replaceChildren(...mem.players.slice(0, mem.n).map((p, i) => make('div', { innerHTML: `<svg viewBox="0 0 100 185" aria-hidden="true"><defs><clipPath id="c${i}"><rect x="0" width="100" height="185" y="185"/></clipPath></defs><path d="${MAN}" fill="#ffffffcc" stroke="#3f7fbe" stroke-width="4" stroke-linejoin="round"/><path d="${MAN}" fill="#5b9bd8" clip-path="url(#c${i})"/></svg><h2></h2>` })));
  values.slice(0, mem.n).forEach((v, i) => { const d = box.children[i], n = names()[i]; d.querySelector('rect').setAttribute('y', 185 * (1 - Math.max(0, v))); const t = v < -1.5 ? `Where are you, ${n}?` : v < 0 ? `Step back a little, ${n}` : v < 1 ? `Stand still, ${n}` : 'Ready!'; const h = d.querySelector('h2'); if (h.textContent != t) h.textContent = t });
}
const ARROW = { jump: '<svg viewBox="0 0 100 100"><path d="M50 6 92 50H68v42H32V50H8z" fill="#fff" stroke="#3f7fbe" stroke-width="7" stroke-linejoin="round"/></svg><b>Jump!</b>', side: '<svg viewBox="0 0 150 100"><path d="M6 50 46 12v22h58V12l40 38-40 38V66H46v22z" fill="#fff" stroke="#3f7fbe" stroke-width="7" stroke-linejoin="round"/></svg><b>Step!</b>' }, timers = [];
const cue = (i, kind) => { const d = $('#cues').children[i]; d.className = kind; d.innerHTML = ARROW[kind] ?? ''; clearTimeout(timers[i]); if (kind) timers[i] = setTimeout(cue, 2600, i, '') };
// Both players often get the same cue in the same picture, but she has one voice: they take turns to be called by name
let told = [], turn = 1; const tell = (cue, i, urgent = false) => { if (!told.length) setTimeout(() => {
  const all = told.some(t => t.urgent) ? told.filter(t => t.urgent) : told; told = [];
  if (!all.length) return; const one = all.length > 1 ? all.find(t => t.i != turn) ?? all[0] : all[0]; if (all.length > 1) turn = one.i; say(one.cue, one.i, one.urgent) }); told.push({ cue, i, urgent }) };
let count = 0, tick = 0, lastStars = -1; const events = globalThis.events = []; // the last things that happened, for looking into trouble
function event(kind, i) {
  events.push([+(performance.now() / 1000).toFixed(2), kind, i, +video.currentTime.toFixed(2)]); if (events.length > 200) events.shift();
  if (kind == 1) { cue(i, 'jump'); tell('jump', i, true) } if (kind == 2) { cue(i, 'side'); tell('side', i, true) }
  if (kind == 3 || kind == 4) { cue(i, ''); tell(kind == 3 ? 'jumped' : 'dodged', i) } if (kind == 5) { cue(i, ''); effect('bump'); tell('bump', i) }
  if (kind == 6) { effect('star'); if (++count % 4 == 0) tell('star', i) } if (kind == 7) tell('slow', i);
  if (kind == 8) { $('#wait h2').textContent = "Come back to your spot. I'll wait right here!"; $('#wait').hidden = false; say('back', -1, true) } if (kind == 9) $('#wait').hidden = true;
  if (kind == 10) tell('halfway', i, true); if (kind == 11) { effect('finish'); say('finish', -1, true) } if (kind == 12) say('go', -1, true); if (kind == 13) effect('jump');
}
function state([next, stars, left, ...checks]) {
  if (next != screen) { screen = next; cue(0, ''); cue(1, ''); if (round) show(...[[], ['check'], ['count'], ['top', 'cues'], ['end']][next]); tick = 0; lastStars = -1;
    if (next == 4) { $('#hooray').textContent = `You did it, ${names().join(' and ')}!`; $('#got').textContent = `★ ${stars} star${stars == 1 ? '' : 's'}` } }
  if (next == 1) check(checks);
  if (next == 2) { const n = left > 2.7 ? 3 : left > 1.8 ? 2 : left > .9 ? 1 : 'Go!'; if (n != tick) { tick = n; $('#count').textContent = n; $('#count').className = 'screen middle' + (n == 'Go!' ? ' go' : ''); effect('tick') } }
  if (next == 3) { $('#left').style.width = `${100 * (1 - left / 120)}%`; if (stars != lastStars) { lastStars = stars; $('#stars').textContent = `★ ${stars}` } }
  if (round && !byKeys && tracking.fault) { const f = tracking.fault; tracking.fault = ''; trouble(Error(f)) }
}

// ---------- the panel for grown-ups
const slider = (label, key, low, high) => { const i = make('input', { type: 'range', min: low, max: high, step: (high - low) / 40, value: mem[key], oninput() { mem[key] = +i.value; keep() } }); return make('label', {}, label, i) };
async function grown() {
  const list = await cameras().catch(() => []), pick = make('select', { onchange() { mem.camera = pick.value; keep(); if (round && !byKeys) startCamera(mem.n, mem.camera || undefined).then(go, trouble) /* another view: he has to be measured again */ } }, make('option', { value: '', textContent: 'The usual one' }), ...list.filter(c => c.deviceId).map((c, i) => make('option', { value: c.deviceId, textContent: c.label || `Camera ${i + 1}` }))); pick.value = mem.camera; if (pick.selectedIndex < 0) pick.value = '';
  $('#grown form').replaceChildren(slider('How high a jump must be', 'jump', .08, .45), slider('How lively running must be', 'run', .03, .2), slider('How wide a side step must be', 'step', .3, 1.2), slider('Big sister', 'voice', 0, 1.5), slider('Music', 'music', 0, 1), slider('Sound effects', 'effects', 0, 1), make('label', {}, 'Camera', pick),
    make('button', { type: 'button', textContent: 'Back to how it was', onclick() { for (const k of ['jump', 'run', 'step', 'voice', 'music', 'effects']) mem[k] = START[k]; keep(); grown() } }), make('button', { textContent: 'Done' }));
  if (!$('#grown').open) $('#grown').showModal();
}
let holding; $('#corner').onpointerdown = () => { holding = setTimeout(grown, 2000) }; for (const e of ['pointerup', 'pointerleave', 'pointercancel']) $('#corner').addEventListener(e, () => clearTimeout(holding));
$('#corner').onkeydown = e => { if (e.code == 'Enter' && !e.repeat) holding = setTimeout(grown, 2000) }; $('#corner').onkeyup = () => clearTimeout(holding);

// ---------- the game
const rgb = hex => [1, 3, 5].map(i => parseInt(hex.slice(i, i + 2), 16) / 255);
const look = p => [HAIR[p.hair], SKIN[p.skin], SHIRT[p.shirt], CAST[p.who][1], CAST[p.who][2]].flatMap(rgb);
start('game', '/', m => ({
  rumi_bodies(at) { m.f32(at, 28).set(latest()) },
  rumi_keys() { const k = held | tapped; tapped = 0; return k },
  rumi_setup(at) { m.f32(at, 38).set([round, mem.n, mem.players[0].who, mem.players[1].who, ...look(mem.players[0]), ...look(mem.players[1]), byKeys ? 1 : 0, mem.jump, mem.run, mem.step]) },
  rumi_event: event, rumi_state(at) { state([...m.f32(at, 5)]) },
}));
