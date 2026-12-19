export type ConversationMode = "classic" | "live";

export type WakeMode = "off" | "test" | "on";

export interface ConversationStatus {
  effective?: ConversationMode | null;
  wake: WakeMode;
  pauseMs: number;
  follow: number;
  enabled: boolean;
  running: boolean;
  mode: ConversationMode;
}

export type ConversationChange = { pauseMs: number } | { follow: number } | { wake: WakeMode } | { enabled: boolean } | { mode: ConversationMode };

export type VoiceAction = "status" | "start" | "finish" | "cancel" | "keep";

export interface VoiceStatus {
  generation?: string;
  wakeState?: string;
  detections?: number;
  silent?: boolean;
  wakeStats?: { speech: number; weak: number; late: number; similar: number; other: number } | null;
  mode?: ConversationMode;
  state: "off" | "unavailable" | "idle" | "starting" | "recording" | "processing" | "listening" | "closing" | "error";
  owned: boolean;
  error: string | null;
}
