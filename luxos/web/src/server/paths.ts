import { homedir } from "node:os";
import { join } from "node:path";

const home = join(homedir(), "Lux");
export const paths = {
  player: join(home, "tmp/player"),
  conversation: join(home, "config/conversation"),
  voices: join(home, "models/piper"),
  vision: join(home, "runtime/vision"),
  detectors: join(home, "models/vision"),
  speakerTest: join(home, "assets/audio/speaker-test.mp3"),
};
