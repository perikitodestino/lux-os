import { homedir } from "node:os";
import { join } from "node:path";

const home = join(homedir(), "Lux");
export const paths = {
  player: join(home, "tmp/player"),
  conversation: join(home, "config/conversation"),
  recognition: join(home, "models/whisper"),
  inference: join(home, "runtime/whisper/stt-v1"),
  synthesis: join(home, "models/tts-v1"),
  speechRuntime: join(home, "runtime/tts-v1"),
  voices: join(home, "models/piper"),
  vision: join(home, "runtime/vision"),
  detectors: join(home, "models/vision"),
  speakerTest: join(home, "assets/audio/speaker-test.mp3"),
};
