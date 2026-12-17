import { spawn, type ChildProcess } from "node:child_process";
import { once } from "node:events";
import { controlVolume, controlVolumeId } from "./volume";

let player: ChildProcess | undefined;
let failed = false;
let queue = Promise.resolve();

export function mixer(change?: Parameters<typeof controlVolume>[0] | { test: boolean }) {
  const operation = queue.then(async () => {
    if (change && "test" in change) {
      failed = false;
      if (change.test && !player) {
        const child = spawn("python3", ["speaker_test.py", await controlVolumeId()], {
          stdio: ["pipe", "ignore", "inherit"],
        });
        player = child;
        child.once("close", code => {
          failed = code !== 0;
          player = undefined;
        });
        await once(child, "spawn");
      } else if (!change.test && player) {
        const done = once(player, "close");
        player.stdin?.end();
        await done;
      }
    } else if (change && !player) {
      await controlVolume(change);
    }
    const state = await controlVolume();
    return { ...state, testing: !!player, testFailed: failed };
  });
  queue = operation.then(() => {}, () => {});
  return operation;
}
