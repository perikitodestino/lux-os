import {
  Activity, AudioLines, Camera, CircuitBoard, FlaskConical, Gamepad2,
  Gauge, House, Music, Map, MessagesSquare, Mic, Orbit, PlugZap, Settings2, Thermometer,
  Zap, type LucideIcon,
} from "lucide-react";

export type Entry = {
  title: string;
  icon: LucideIcon;
  href?: string;
  keywords?: string;
};

export type Feature = Entry & { href: string; description: string; equipment: string };

export const experiments: (Feature & { feed: string })[] = [
  { title: "Clima", icon: Thermometer, href: "/experiments/climate/", equipment: "BMP180 · DHT11", feed: "/api/sensors/bmp180",
    description: "Compara temperaturas y consulta humedad, presión y altitud relativa.", keywords: "temperatura aire barómetro" },
  { title: "Orientación", icon: Orbit, href: "/experiments/imu/", equipment: "IMU", feed: "/api/sensors/imu",
    description: "Observa la inclinación, el giro y la aceleración al mover la placa.", keywords: "acelerómetro giroscopio MPU-6050 MPU-6500" },
  { title: "Sonido y palmadas", icon: Mic, href: "/sound/", equipment: "Micrófono · Govee", feed: "/api/sensors/sound",
    description: "Ajusta el umbral de sonido y prueba el encendido de la luz con dos palmadas.", keywords: "H6008 A0 D0" },
];

export const games: Feature[] = [
  { title: "Chispa al vuelo", icon: Zap, href: "/flight/", equipment: "Tacto · Teclado · Ratón",
    description: "Da impulsos a Chispa y vuela entre los pistones. ¿Cuántos vas a esquivar?", keywords: "GP16 sensor capacitivo TTP223" },
];

export const navigation: { name: string; items: Entry[] }[] = [
  { name: "Robot", items: [
    { title: "Resumen", icon: House, href: "/", keywords: "portada principal inicio" },
    { title: "Conversación", icon: MessagesSquare, href: "/conversation/", keywords: "hablar voz gpt live clásico" },
    { title: "Cámara", icon: Camera, href: "/camera/", keywords: "USB CSI foto visión gestos seguimiento facial" },
    { title: "Audio", icon: AudioLines, href: "/audio/", keywords: "volumen silencio altavoz micrófono" },
    { title: "Movimiento", icon: Gauge, href: "/drive/", keywords: "GameSir mando motores ruedas telemetría" },
    { title: "Sensores", icon: CircuitBoard },
    { title: "Navegación", icon: Map },
    { title: "Energía", icon: PlugZap },
  ] },
  { name: "Laboratorio", items: [
    { title: "Experimentos", icon: FlaskConical, href: "/experiments/", keywords: "sensores banco pruebas pico" },
    { title: "Reproductor", icon: Music, href: "/player/", keywords: "mp3 música canción audio altavoces" },
    { title: "Juegos", icon: Gamepad2, href: "/games/", keywords: "jugar" },
  ] },
  { name: "Sistema", items: [
    { title: "Diagnóstico", icon: Activity, href: "/system/", keywords: "estado hardware periféricos dispositivos servicios cpu disco red" },
    { title: "Configuración", icon: Settings2, href: "/settings/", keywords: "preferencias ajustes modo conversación" },
  ] },
];

export const destinations = [...navigation.flatMap(group => group.items), ...experiments, ...games]
  .filter((entry): entry is Entry & { href: string } => !!entry.href);

export function route(path: string) {
  const url = path.replace(/\/*$/, "/");
  const parent = experiments.some(item => item.href === url) ? "/experiments/"
    : games.some(item => item.href === url) ? "/games/" : url;
  const section = navigation.find(group => group.items.some(item => item.href === parent));
  return {
    active: parent,
    title: destinations.find(item => item.href === url)?.title ?? "LuxOS",
    category: section?.name ?? "LuxOS",
    back: parent !== url ? destinations.find(item => item.href === parent) : undefined,
  };
}

export function search(query: string) {
  const normalize = (s: string) => s.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase();
  const tokens = normalize(query.trim()).split(/\s+/);
  return destinations.filter(item => {
    const terms = normalize([item.title, item.keywords, "equipment" in item ? item.equipment : ""].join(" "));
    return tokens.every(token => terms.includes(token));
  });
}
