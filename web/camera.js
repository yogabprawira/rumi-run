// The webcam. Its picture goes to seer.js in this same page and nowhere else: only 7 numbers for each body reach the game.
const PEOPLE = 4, FIELDS = 7, found = new Float32Array(PEOPLE * FIELDS);
export const video = Object.assign(document.createElement('video'), { muted: true, playsInline: true });
export const tracking = { readings: 0, ms: 0, fault: '' };
let worker, stream, read = 0;

/// One body as the game wants it (rules/track.blood, Body): in picture heights, y down, not mirrored.
export function body(marks, aspect) {
  const mid = (a, b, k) => (marks[a][k] + marks[b][k]) / 2, sure = Math.min(...[11, 12, 23, 24].map(i => marks[i].visibility ?? 1));
  return [mid(23, 24, 'x') * aspect, mid(23, 24, 'y'), mid(11, 12, 'y'), marks[25].y, marks[26].y, Math.max(marks[27].y, marks[28].y), sure];
}
/// Nothing new for a second (camera unplugged, reader stuck): then nobody is seen.
export const latest = () => performance.now() - read > 1000 ? found.fill(0) : found;
export const cameras = async () => (await navigator.mediaDevices.enumerateDevices()).filter(d => d.kind == 'videoinput');

export async function startCamera(people = 1, deviceId, model = new URLSearchParams(location.search).get('model') ?? 'full') {
  stopCamera();
  // ?film: a filmed stand-in with known moves (art/film.py) instead of the webcam
  if (new URLSearchParams(location.search).has('film')) { video.src = `/test/${new URLSearchParams(location.search).get('film') || 'film'}.mp4`; video.loop = true; await video.play(); stream = video.captureStream() }
  else {
    stream = await navigator.mediaDevices.getUserMedia({ audio: false, video: { width: 640, height: 480, frameRate: { ideal: 30 }, ...(deviceId ? { deviceId: { exact: deviceId } } : { facingMode: 'user' }) } });
    video.srcObject = stream; await video.play();
  }
  // one more than play, so that a passer-by is seen as somebody else
  if (worker) worker.postMessage({ people: people + 1 });
  else {
    worker = new Worker(new URL('./seer.js', import.meta.url), { type: 'module' });
    await new Promise((ready, fail) => { worker.onmessage = ({ data }) => data.ready ? ready() : fail(Error(data.fault)); worker.onerror = e => fail(Error(e.message)); worker.postMessage({ open: model, people: people + 1 }) });
  }
  const mine = stream; let busy = false;
  worker.onmessage = ({ data: { landmarks, ms, fault } }) => {
    busy = false; if (fault) { tracking.fault = fault; return }
    if (stream !== mine) return;
    found.fill(0); landmarks.slice(0, PEOPLE).forEach((m, i) => found.set(body(m, video.videoWidth / video.videoHeight), i * FIELDS));
    read = performance.now(); tracking.readings++; tracking.ms += (ms - tracking.ms) * .1;
  };
  const look = async () => {
    if (stream !== mine) return;
    video.requestVideoFrameCallback(look); if (busy) return; busy = true;
    try { const picture = await createImageBitmap(video); worker.postMessage({ picture, at: performance.now() }, [picture]) } catch { busy = false }
  };
  video.requestVideoFrameCallback(look);
}
export function stopCamera() { stream?.getTracks().forEach(t => t.stop()); stream = null; found.fill(0) }
