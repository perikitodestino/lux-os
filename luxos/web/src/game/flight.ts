export const WIDTH = 480;
export const HEIGHT = 270;
export const FLOOR = HEIGHT - 12;
export const BIRD_X = 108;
export const GATE_WIDTH = 38;
export const STEP = 1 / 120;

export interface Gate {
  x: number;
  center: number;
  gap: number;
  passed: boolean;
}

export type Phase = "ready" | "flying" | "crashed" | "over" | "paused";

export class Flight {
  phase: Phase = "ready";
  distance = 0;
  y = 131;
  vy = 0;
  score = 0;
  sinceFlap = 1;
  sincePoint = 1;
  sinceCrash = 0;
  gates: Gate[] = [{ x: 331, center: 127, gap: 112, passed: false }];

  flap() {
    if (this.phase === "over" || this.phase === "crashed") return;
    this.phase = "flying";
    this.vy = -164;
    this.sinceFlap = 0;
  }

  private addGate(previous: Gate) {
    const gap = Math.max(79, 111 - this.score * 1.4);
    // Keep consecutive openings reachable without a burst of taps.
    const delta = Math.round((Math.random() * 2 - 1) * 55);
    const center = Math.max(78, Math.min(FLOOR - 78, previous.center + delta));
    this.gates.push({ x: previous.x + 169, center, gap, passed: false });
  }

  private hitsGate(gate: Gate) {
    // Match the broad metal lips and narrower piston behind them.
    const dx = Math.abs(BIRD_X - gate.x);
    const dy = Math.abs(this.y - gate.center) - gate.gap / 2;
    const edge = (dy > 21 ? GATE_WIDTH - 8 : GATE_WIDTH) / 2;
    const x = Math.max(0, dx - edge) / 9;
    const y = Math.max(0, -dy) / 7;
    return x * x + y * y < 1;
  }

  step() {
    if (this.phase === "crashed") {
      this.sinceCrash += STEP;
      if (this.sinceCrash > 0.42) this.phase = "over";
      return;
    }
    if (this.phase !== "flying") return;

    this.sinceFlap += STEP;
    this.sincePoint += STEP;
    this.vy = Math.min(232, this.vy + 490 * STEP);
    this.y += this.vy * STEP;
    const scroll = (86 + Math.min(42, this.score * 1.55)) * STEP;
    this.distance += scroll;
    for (const gate of this.gates) gate.x -= scroll;

    if (this.y < 7 || this.y > FLOOR - 7 || this.gates.some(gate => this.hitsGate(gate))) {
      this.phase = "crashed";
      return;
    }
    for (const gate of this.gates) {
      if (!gate.passed && gate.x + GATE_WIDTH / 2 < BIRD_X - 9) {
        gate.passed = true;
        this.score++;
        this.sincePoint = 0;
      }
    }
    const last = this.gates[this.gates.length - 1];
    if (last.x < WIDTH - 135) this.addGate(last);
    if (this.gates[0].x < -GATE_WIDTH) this.gates.shift();
  }
}
