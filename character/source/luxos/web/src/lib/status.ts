export type Presence = "available" | "missing" | "unknown";
export type CameraPresence = Presence | "unavailable";
export type Jack = "plugged" | "unplugged" | "unknown";

export interface AudioPort {
  state: Presence;
  jack: Jack;
}

export interface HardwareStatus {
  camera: CameraPresence;
  microphone: AudioPort;
  speaker: AudioPort;
  pico: Presence;
  conversation: "active" | "inactive" | "unknown";
}

export const unknownStatus: HardwareStatus = {
  camera: "unknown",
  microphone: { state: "unknown", jack: "unknown" },
  speaker: { state: "unknown", jack: "unknown" },
  pico: "unknown",
  conversation: "unknown",
};
