import { Activity, AudioLines, Camera, Gamepad2, LockKeyhole, Settings, Speech } from "lucide-react";

const icons = { camera: Camera, audio: AudioLines, sensors: Activity, drive: Gamepad2, voice: Speech, settings: Settings };

export interface Section {
  id: keyof typeof icons;
  title: string;
  description: string;
  href?: string;
  statusLabel?: string;
  details?: readonly string[];
}

export default function SectionCard({ id, title, description, href, statusLabel, details }: Section) {
  const Icon = icons[id];
  const Card = href ? "a" : "div";

  return (
    <Card
      className="section-card"
      href={href}
      role={href ? undefined : "link"}
      aria-disabled={href ? undefined : true}
    >
      <div className="card-top">
        <span className="card-icon"><Icon size={34} strokeWidth={1.6} aria-hidden="true" /></span>
        {href ? (
          <span className="card-status"><span className="status-dot" />{statusLabel ?? "Disponible"}</span>
        ) : (
          <span className="card-status"><LockKeyhole size={15} aria-hidden="true" />{statusLabel ?? "En preparación"}</span>
        )}
      </div>
      <div className="card-copy">
        <h2>{title}</h2>
        <p>{description}</p>
        {details && (
          <ul className="card-details">
            {details.map((detail) => <li key={detail}>{detail}</li>)}
          </ul>
        )}
      </div>
    </Card>
  );
}
