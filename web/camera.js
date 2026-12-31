// The webcam and MediaPipe. The picture never leaves this page: only 7 numbers for each body go to the game.
import { FilesetResolver, PoseLandmarker } from './vendor/mediapipe/vision_bundle.mjs';
const PEOPLE = 4, FIELDS = 7, found = new Float32Array(PEOPLE * FIELDS);
export const video = Object.assign(document.createElement('video'), { muted: true, playsInline: true });
export const tracking = { readings: 0, ms: 0 };
let seer, stream;

/// One body as the game wants it (game/track.blood, Body): in picture heights, y down, not mirrored.
export function body(marks, aspect) {
  const mid = (a, b, k) => (marks[a][k] + marks[b][k]) / 2, sure = Math.min(...[11, 12, 23, 24].map(i => marks[i].visibility ?? 1));
  return [mid(23, 24, 'x') * aspect, mid(23, 24, 'y'), mid(11, 12, 'y'), marks[25].y, marks[26].y, Math.max(marks[27].y, marks[28].y), sure];
}
export const latest = () => found;

export async function startCamera(people = 1, deviceId, model = 'full') {
  stopCamera();
  stream = await navigator.mediaDevices.getUserMedia({ audio: false, video: { width: 640, height: 480, frameRate: { ideal: 30 }, ...(deviceId ? { deviceId: { exact: deviceId } } : { facingMode: 'user' }) } });
  video.srcObject = stream; await video.play();
  const files = await FilesetResolver.forVisionTasks('/vendor/mediapipe/wasm');
  seer ??= await PoseLandmarker.createFromOptions(files, { baseOptions: { modelAssetPath: `/vendor/mediapipe/pose_landmarker_${model}.task`, delegate: 'GPU' }, runningMode: 'VIDEO', numPoses: 2 });
  await seer.setOptions({ numPoses: people > 1 ? 3 : 2 });
  const mine = stream, look = () => {
    if (stream !== mine) return;
    const from = performance.now(), { landmarks } = seer.detectForVideo(video, from), aspect = video.videoWidth / video.videoHeight;
    found.fill(0); landmarks.slice(0, PEOPLE).forEach((m, i) => found.set(body(m, aspect), i * FIELDS));
    tracking.readings++; tracking.ms += (performance.now() - from - tracking.ms) * .1;
    video.requestVideoFrameCallback(look);
  };
  video.requestVideoFrameCallback(look);
}
export function stopCamera() { stream?.getTracks().forEach(t => t.stop()); stream = null; found.fill(0) }
