import { BIRD_X, FLOOR, GATE_WIDTH, WIDTH, type Flight } from "./flight";
import { makeSkyline } from "./skyline";

type Paint = CanvasRenderingContext2D;

const ink = "#181833";
const colors: Record<string, string> = {
  k: ink, w: "#fffbe2", g: "#ffc448", o: "#ef7543", s: "#ada0b9",
  r: "#e24160", p: "#ff7680", c: "#48f7ff", b: "#2b4664",
};

const body = [
  "          kk        ",
  "         kcck       ",
  "          kk        ",
  "           k        ",
  "       kkkkkkkk     ",
  "     kkwwwwwwwwkk   ",
  "    kwwwwwwwwwwwsk  ",
  "   kwgggggkkkkkkkk  ",
  "   kwggggkbbbbbbbkk ",
  "  kwgggggkbkkkcckkk ",
  "  kwggoggkkkkkcckkk ",
  "  kggogggkkkkkkkkkgk",
  "   kogggggswwwwwkgggk",
  "   krrogggswwwwwkoook",
  "  kprrrrrrrssssk kkk ",
  "   kkrrrrrrrrkk     ",
  "     kkkkkkkk       ",
];
const wing = [
  " kkkkkkk   ",
  "kwwwwwwwkk ",
  "ksgggggggwk",
  " kwoooggogk",
  "  kswwwwgok",
  "   ksssoook",
  "    kkkkkk ",
];

function sprite(ctx: Paint, rows: string[], x: number, y: number) {
  rows.forEach((row, i) => {
    for (let j = 0; j < row.length; j++) {
      if (row[j] === " ") continue;
      ctx.fillStyle = colors[row[j]];
      ctx.fillRect(x + j, y + i, 1, 1);
    }
  });
}

function bird(ctx: Paint, y: number, time: number, flight: Flight) {
  const active = flight.phase === "flying";
  const lift = flight.sinceFlap;
  ctx.save();
  ctx.translate(BIRD_X, Math.round(y));
  if (active) ctx.rotate(Math.max(-.25, Math.min(.55, flight.vy / 380)));
  for (let i = 0; i < 13; i++) {
    const wave = Math.round(Math.sin(time * 16 - i * .45) * (1 + i * .11));
    ctx.fillStyle = ink;
    ctx.fillRect(-6 - i, 2 + wave, 1, 5);
    ctx.fillStyle = i % 4 === 0 ? "#ff9474" : "#fc4d5a";
    ctx.fillRect(-6 - i, 3 + wave, 1, 2);
    ctx.fillStyle = "#b42b5d";
    ctx.fillRect(-6 - i, 5 + wave, 1, 1);
  }
  sprite(ctx, body, -10, -10);
  ctx.save();
  ctx.translate(-3, 0);
  ctx.rotate(active ? -.55 + Math.min(lift * 4.5, 1.1) : Math.sin(time * 10) * .45);
  sprite(ctx, wing, -10, -3);
  ctx.restore();
  ctx.restore();
}

function piston(ctx: Paint, x: number, end: number, direction: number) {
  // Both pistons are painted from the lip of the opening outwards.
  ctx.save();
  ctx.translate(x, Math.round(end));
  ctx.scale(1, direction);
  function rect(color: string, left: number, top: number, width: number, height: number) {
    ctx.fillStyle = color;
    ctx.fillRect(left, top, width, height);
  }
  rect(ink, -15, 14, 30, 240);
  for (const [left, width, color] of [
    [-13, 26, "#244865"], [-13, 3, "#5388a0"], [-12, 1, "#a9e3dc"],
    [-9, 17, "#32647b"], [-8, 2, "#4e8e9b"], [-4, 9, "#192743"],
    [-3, 2, "#385776"], [8, 2, "#19324e"], [11, 1, "#457889"],
  ] as const) rect(color, left, 16, width, 240);
  for (let y = 27; y < 246; y += 38) {
    rect("#65d9d3", -1, y, 2, 10);
    rect("#c7fff0", -1, y, 2, 2);
    rect(ink, -16, y + 18, 32, 7);
    rect("#407489", -14, y + 19, 28, 3);
    rect("#79bbc0", -13, y + 19, 5, 2);
  }
  rect(ink, -GATE_WIDTH / 2, 2, GATE_WIDTH, 17);
  rect(ink, -17, 0, 34, 21);
  rect("#306079", -17, 3, 34, 14);
  rect("#63aaaf", -16, 2, 32, 2);
  rect("#15334a", -17, 5, 34, 7);
  for (let j = 0; j < 5; j++) {
    for (let dx = -16; dx < 16; dx++) {
      if ((dx + 24 + j) % 8 < 4) rect(j < 3 ? "#ffdc62" : "#ee9756", dx, j + 6, 1, 1);
    }
  }
  rect("#5a99a6", -16, 13, 32, 1);
  rect("#22304c", -15, 17, 30, 2);
  for (const dx of [-13, 11]) {
    rect("#192841", dx - 1, 14, 4, 4);
    rect("#a9e3dc", dx, 14, 2, 2);
  }
  rect("#6affea", -10, 1, 20, 2);
  rect("#e7fff5", -7, 1, 14, 1);
  ctx.restore();
}

function spark(ctx: Paint, x: number, y: number, size: number, color: string) {
  ctx.fillStyle = color;
  ctx.fillRect(Math.round(x) - size, Math.round(y), size * 2 + 1, 1);
  ctx.fillRect(Math.round(x), Math.round(y) - size, 1, size * 2 + 1);
}

export function makeScene(canvas: HTMLCanvasElement) {
  const ctx = canvas.getContext("2d", { alpha: false })!;
  ctx.imageSmoothingEnabled = false;
  const skyline = makeSkyline();
  return (flight: Flight, time: number) => {
    const { phase, distance, sinceFlap, sinceCrash } = flight;
    const y = flight.y + (phase === "ready" ? Math.sin(time * 3.8) * 3 : 0);
    skyline(ctx, distance, time);
    for (const gate of flight.gates) {
      const x = Math.round(gate.x);
      piston(ctx, x, gate.center - gate.gap / 2, -1);
      piston(ctx, x, gate.center + gate.gap / 2, 1);
    }
    ctx.fillStyle = ink;
    ctx.fillRect(0, FLOOR, WIDTH, 12);
    for (let x = -(Math.floor(distance) % 32); x < WIDTH; x += 32) {
      ctx.fillStyle = "#677397";
      ctx.fillRect(x, FLOOR + 1, 31, 3);
      ctx.fillStyle = "#ffd299";
      ctx.fillRect(x, FLOOR + 1, 31, 1);
      ctx.fillStyle = "#45446d";
      ctx.fillRect(x + 2, FLOOR + 5, 27, 4);
      ctx.fillStyle = "#64d6ce";
      ctx.fillRect(x + 10, FLOOR + 6, 10, 1);
    }
    if (phase === "crashed" || phase === "over") {
      for (let i = 0; i < 18; i++) {
        const d = sinceCrash * (i % 3 === 0 ? 110 : 66);
        spark(ctx, BIRD_X + Math.cos(i * 2.4) * d, y + Math.sin(i * 2.4) * d + d * d / 90,
          Math.round(2 - 4 * sinceCrash), i % 2 ? "#fffcd6" : "#ff7652");
      }
      return;
    }
    for (let i = 0; i < 8; i++) {
      const t = (time * 1.6 + i / 8) % 1;
      spark(ctx, BIRD_X - 14 - 38 * t, y + 3 + 9 * t * Math.sin(i * 9),
        t < .32 ? 1 : 0, i % 2 ? "#fffbd7" : "#91ffff");
    }
    if (sinceFlap < .27) {
      for (let i = -2; i < 3; i++) spark(ctx, BIRD_X - 6 + i * (3 + sinceFlap * 12),
        y + 8 + sinceFlap * (64 - i * i * 7), sinceFlap < .12 ? 1 : 0, "#dbfffa");
    }
    bird(ctx, y, time, flight);
    if (flight.sincePoint < .55) {
      ctx.fillStyle = "#212047";
      ctx.font = "bold 12px monospace";
      const top = Math.round(y - 15 - flight.sincePoint * 27);
      ctx.fillText("+1", BIRD_X - 5, top + 1);
      ctx.fillStyle = "#fff6b8";
      ctx.fillText("+1", BIRD_X - 5, top);
    }
  };
}
