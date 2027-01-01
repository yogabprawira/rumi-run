// The webcam. Its picture goes to seer.js in this same page and nowhere else: only 7 numbers for each body reach the game.
const PEOPLE = 4, FIELDS = 7, found = new Float32Array(PEOPLE * FIELDS);
export const video = Object.assign(document.createElement('video'), { muted: true, playsInline: true });
export const tracking = { readings: 0, ms: 0, fault: '' };
let worker, stream, read = 0, call = 0;

/// One body as the game wants it (rules/track.blood, Body): in picture heights, y down, not mirrored.
export function body(marks, aspect) {
  const mid = (a, b, k) => (marks[a][k] + marks[b][k]) / 2, sure = Math.min(...[11, 12, 23, 24].map(i => marks[i].visibility ?? 1));
  return [mid(23, 24, 'x') * aspect, mid(23, 24, 'y'), mid(11, 12, 'y'), marks[25].y, marks[26].y, Math.max(marks[27].y, marks[28].y), sure];
}
/// Nothing new for a second (camera unplugged, reader stuck): then nobody is seen.
export const latest = () => performance.now() - read > 1000 ? found.fill(0) : found;
export const cameras = async () => (await navigator.mediaDevices.enumerateDevices()).filter(d => d.kind == 'videoinput');

export async function startCamera(people = 1, deviceId, model = new URLSearchParams(location.search).get('model') ?? 'full') {
  stopCamera(); tracking.fault = ''; const mine = ++call, late = () => mine != call, over = () => new DOMException('a newer camera was asked for', 'AbortError');
  // ?film: a filmed stand-in with known moves (art/film.py) instead of the webcam
  if (new URLSearchParams(location.search).has('film')) { video.src = `/test/${new URLSearchParams(location.search).get('film') || 'film'}.mp4`; video.loop = true; await video.play(); stream = video.captureStream() }
  else {
    const ask = more => navigator.mediaDevices.getUserMedia({ audio: false, video: { width: 640, height: 480, frameRate: { ideal: 30 }, ...more } }), usual = { facingMode: 'user' };
    // the camera he chose may be unplugged today
    const got = await (deviceId ? ask({ deviceId: { exact: deviceId } }).catch(e => { if (e.name == 'OverconstrainedError' || e.name == 'NotFoundError') return ask(usual); throw e }) : ask(usual));
    // he went home meanwhile, or chose again: this one must not stay on
    if (late()) { got.getTracks().forEach(t => t.stop()); throw over() }
    stream = got; got.getVideoTracks()[0].onended = () => { if (!late()) tracking.fault = 'The camera was unplugged. Plug it in, then try again.' };
    video.srcObject = stream; await video.play();
  }
  // one more than play, so that a passer-by is seen as somebody else
  if (worker) worker.postMessage({ people: people + 1 });
  else {
    worker = new Worker(new URL('./seer.js', import.meta.url), { type: 'module' });
    await new Promise((ready, fail) => { worker.onmessage = ({ data }) => data.ready ? ready() : fail(Error(data.fault)); worker.onerror = e => fail(Error(e.message)); worker.postMessage({ open: model, people: people + 1 }) }).catch(e => { worker.terminate(); worker = null; throw e });
  }
  if (late()) throw over();
  let busy = false;
  worker.onmessage = ({ data: { landmarks, ms, fault } }) => {
    busy = false; if (fault) { tracking.fault = fault; worker?.terminate(); worker = null; return }
    if (late()) return;
    found.fill(0); landmarks.slice(0, PEOPLE).forEach((m, i) => found.set(body(m, video.videoWidth / video.videoHeight), i * FIELDS));
    read = performance.now(); tracking.readings++; tracking.ms += (ms - tracking.ms) * .1;
  };
  const look = async () => {
    if (late()) return;
    video.requestVideoFrameCallback(look); if (busy) return; busy = true;
    try { const picture = await createImageBitmap(video); worker.postMessage({ picture, at: performance.now() }, [picture]) } catch { busy = false }
  };
  video.requestVideoFrameCallback(look);
}
export function stopCamera() { call++; stream?.getTracks().forEach(t => t.stop()); stream = null; found.fill(0) }
