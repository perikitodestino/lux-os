export type ConversationMode = "classic" | "live";

export interface ConversationStatus {
  enabled: boolean;
  running: boolean;
  mode: ConversationMode;
}

export type ConversationChange = { enabled: boolean } | { mode: ConversationMode };

export type VoiceAction = "status" | "start" | "finish" | "cancel" | "keep";

export interface VoiceStatus {
  mode?: ConversationMode;
  state: "off" | "unavailable" | "idle" | "starting" | "recording" | "processing" | "listening" | "closing" | "error";
  owned: boolean;
  error: string | null;
}
