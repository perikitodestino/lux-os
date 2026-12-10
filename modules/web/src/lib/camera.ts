export type CameraSource = "csi" | "usb";

export function cameraSource(value: string | null): CameraSource {
  return value === "usb" ? "usb" : "csi";
}
