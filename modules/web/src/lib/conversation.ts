export type ConversationMode = "classic" | "live";

export interface ConversationStatus {
  enabled: boolean;
  running: boolean;
  mode: ConversationMode;
}

export type ConversationChange = { enabled: boolean } | { mode: ConversationMode };
