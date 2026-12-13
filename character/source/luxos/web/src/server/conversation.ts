import { execFile } from "node:child_process";
import { resolve } from "node:path";
import { promisify } from "node:util";

import type { ConversationChange, ConversationStatus } from "../lib/conversation";

const exec = promisify(execFile);
const launcher = resolve(process.cwd(), "../pi5/main.py");

export async function controlConversation(change?: ConversationChange): Promise<ConversationStatus> {
  const command = !change ? "status" : "mode" in change ? change.mode : change.enabled ? "on" : "off";
  const { stdout } = await exec("/usr/bin/python3", [launcher, "--conversation", command], {
    timeout: change === undefined ? 2000 : 35_000,
  });
  const { enabled, mode } = JSON.parse(stdout);
  if (typeof enabled !== "boolean" || (mode !== "classic" && mode !== "live")) throw new Error("Invalid voice preference");
  const { stdout: state } = await exec("systemctl", ["--user", "show", "lux-voice.service", "-p", "ActiveState", "--value"], {
    timeout: 1800,
  });
  return { enabled, mode, running: state.trim() === "active" };
}
