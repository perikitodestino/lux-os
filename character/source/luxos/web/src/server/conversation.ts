import { execFile } from "node:child_process";
import { resolve } from "node:path";
import { promisify } from "node:util";

import type { ConversationChange, ConversationStatus } from "../lib/conversation";

const exec = promisify(execFile);
const launcher = resolve(process.cwd(), "../pi5/main.py");

export async function controlConversation(change?: ConversationChange): Promise<ConversationStatus> {
  const preference = change && "wake" in change ? change.wake : "status";
  const extra = change && "pauseMs" in change ? ["--pause", String(change.pauseMs)]
    : change && "follow" in change ? ["--follow", String(change.follow)] : [];
  const { stdout: saved } = await exec("/usr/bin/python3", ["-B", "-m", "modules.conversation.preference", preference, ...extra],
    { cwd: resolve(process.cwd(), "../pi5"), timeout: 2000 });
  const { wake, follow, pauseMs } = JSON.parse(saved);
  const command = !change || "wake" in change || "follow" in change || "pauseMs" in change ? "status" : "mode" in change ? change.mode : change.enabled ? "on" : "off";
  const { stdout } = await exec("/usr/bin/python3", [launcher, "--conversation", command], {
    timeout: change === undefined ? 2000 : 35_000,
  });
  const { enabled, mode, effective } = JSON.parse(stdout);
  if (!["off", "test", "on"].includes(wake) || typeof enabled !== "boolean" || (mode !== "classic" && mode !== "live")) throw new Error("Invalid voice preference");
  const { stdout: state } = await exec("systemctl", ["--user", "show", "lux-voice.service", "-p", "ActiveState", "--value"], {
    timeout: 1800,
  });
  return { enabled, wake, follow, pauseMs, mode, effective, running: state.trim() === "active" };
}
