import { execFile } from "node:child_process";
import { resolve } from "node:path";
import { promisify } from "node:util";

import type { ConversationStatus } from "../lib/conversation";

const exec = promisify(execFile);
const launcher = resolve(process.cwd(), "../../main.py");

export async function controlConversation(enabled?: boolean): Promise<ConversationStatus> {
  const command = enabled === undefined ? "status" : enabled ? "on" : "off";
  const { stdout } = await exec("/usr/bin/python3", [launcher, "--conversation", command], {
    timeout: enabled === undefined ? 2000 : 35_000,
  });
  const preference = JSON.parse(stdout).enabled;
  if (typeof preference !== "boolean") throw new Error("Invalid voice preference");
  const { stdout: state } = await exec("systemctl", ["--user", "show", "lux-voice.service", "-p", "ActiveState", "--value"], {
    timeout: 1800,
  });
  return { enabled: preference, running: state.trim() === "active" };
}
