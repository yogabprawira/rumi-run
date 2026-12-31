// Body tracking in a thread of its own, so that it never holds up the drawing. Pictures come in, body points go out, nothing is kept.
import { FilesetResolver, PoseLandmarker } from './vendor/mediapipe/vision_bundle.mjs';
let seer;
onmessage = async ({ data: { open, people, picture, at } }) => {
  try {
    if (open) {
      seer = await PoseLandmarker.createFromOptions(await FilesetResolver.forVisionTasks('/vendor/mediapipe/wasm', true), { baseOptions: { modelAssetPath: `/vendor/mediapipe/pose_landmarker_${open}.task`, delegate: 'GPU' }, canvas: new OffscreenCanvas(1, 1), runningMode: 'VIDEO', numPoses: people });
      return postMessage({ ready: true });
    }
    if (people) return void await seer.setOptions({ numPoses: people });
    const from = performance.now(), { landmarks } = seer.detectForVideo(picture, at); picture.close();
    postMessage({ landmarks, ms: performance.now() - from });
  } catch (e) { picture?.close(); postMessage({ fault: String(e) }) }
};
