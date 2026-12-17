export interface Sample {
  limit?: number;
  transport?: string;
  link: string;
  armed?: boolean;
  report?: string;
  buttons?: string[];
  wheels?: number[];
  mode?: string;
}

export const linkLabels: Record<string, string> = {
  offline: "Sin telemetría", searching: "Buscando GameSir", scanning: "Buscando GameSir",
  "scan-stop": "Buscando GameSir", connecting: "Conectando por Bluetooth",
  connected: "GameSir conectado",
};

export const stopped = [0, 0, 0, 0];

export function driveState(sample?: Sample | null) {
  const values = sample?.wheels;
  const fresh = !!sample && sample.link !== "offline" && Array.isArray(values)
    && values.length === 4 && values.every(value => Number.isInteger(value) && Math.abs(value) <= 100);
  const connected = fresh && sample.link === "connected";
  const report = connected && sample.report;
  const bytes = report && /^(?:[0-9a-f]{2}){6,}$/i.test(report)
    ? report.match(/../g)!.map(value => parseInt(value, 16)) : undefined;
  return {
    fresh, connected, bytes,
    commands: fresh ? values : stopped,
    active: connected ? sample.buttons ?? [] : [],
    label: !sample ? "Sin comprobar" : !fresh ? linkLabels.offline : linkLabels[sample.link] ?? "Esperando mando",
  };
}
