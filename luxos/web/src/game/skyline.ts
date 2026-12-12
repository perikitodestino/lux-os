import { HEIGHT, WIDTH } from "./flight";

type Paint = CanvasRenderingContext2D;

function layer(draw: (ctx: Paint) => void) {
  const canvas = document.createElement("canvas");
  canvas.width = WIDTH;
  canvas.height = HEIGHT;
  const ctx = canvas.getContext("2d")!;
  draw(ctx);
  return canvas;
}

// Seed the landscape once so its silhouettes line up every time the layers wrap.
function randomSource(seed: number) {
  return (max: number) => {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    return Math.floor((seed / 4294967296) * max);
  };
}

function disc(ctx: Paint, x: number, y: number, r: number, color: string) {
  ctx.fillStyle = color;
  for (let dy = -r; dy <= r; dy++) {
    const span = Math.round(Math.sqrt(r * r - dy * dy));
    ctx.fillRect(x - span, y + dy, span * 2 + 1, 1);
  }
}

function sky(ctx: Paint) {
  const gradient = ctx.createLinearGradient(0, 0, 0, 218);
  gradient.addColorStop(0, "#363475");
  gradient.addColorStop(.21, "#8456a0");
  gradient.addColorStop(.45, "#ef829a");
  gradient.addColorStop(.64, "#ffae85");
  gradient.addColorStop(.85, "#ffda8b");
  gradient.addColorStop(1, "#ed9298");
  ctx.fillStyle = gradient;
  ctx.fillRect(0, 0, WIDTH, HEIGHT);
  const random = randomSource(91);
  for (let i = 0; i < 108; i++) {
    const x = random(WIDTH);
    const y = random(88);
    ctx.fillStyle = i % 4 === 0 ? "#fff6cb" : "#ffd7e480";
    ctx.fillRect(x, y, 1, 1);
    if (i % 15 === 0) {
      ctx.fillStyle = "#ffddcf94";
      ctx.fillRect(x - 1, y, 3, 1);
      ctx.fillRect(x, y - 2, 1, 5);
    }
  }
  const sunX = 247;
  const sunY = 138;
  for (const radius of [81, 64, 51, 42]) disc(ctx, sunX, sunY, radius, "#ffdc781f");
  disc(ctx, sunX, sunY, 35, "#fff5b4");
  ctx.fillStyle = "#ffbe83";
  for (let i = 0; i < 4; i++) ctx.fillRect(sunX - 36, sunY + 9 + i * 7, 73, 1 + i);
}

function clouds(ctx: Paint) {
  const random = randomSource(39);
  for (const [x, y, width, height] of [
    [8, 41, 106, 20], [102, 65, 66, 8], [164, 28, 52, 5], [303, 51, 123, 15],
    [427, 79, 45, 10], [10, 106, 65, 11], [165, 90, 62, 6], [258, 124, 66, 7],
    [352, 155, 122, 18], [35, 155, 155, 12], [221, 175, 101, 9],
  ]) {
    const high = y < 80;
    const tops = high ? "#e28aba" : "#ffdaac";
    const bottom = high ? "#b075b6" : "#ffac98";
    ctx.fillStyle = tops;
    ctx.fillRect(x, y, width, 2);
    for (let i = 0; i < 8; i++) {
      const size = 5 + random(Math.ceil(width * .32));
      const dx = random(width - size);
      const h = Math.round(Math.sin(Math.PI * (dx + size / 2) / width) * height * (.45 + random(60) / 100));
      ctx.fillStyle = tops;
      ctx.fillRect(x + dx, y - h, size, h + 1);
      ctx.fillRect(x + dx - 3, y - Math.round(h * .65), size + 6, Math.round(h * .65) + 1);
      ctx.fillStyle = bottom;
      ctx.fillRect(x + dx, y - h + 3, size, Math.max(h - 2, 1));
    }
    ctx.fillStyle = high ? "#e6a1cb" : "#ffe1aa";
    ctx.fillRect(x + 6, y + 4, Math.floor(width * .48), 1);
    ctx.fillRect(x + 18, y + 7, Math.floor(width * .25), 1);
  }
}

function distance(ctx: Paint) {
  const random = randomSource(204);
  const colors = ["#ec9394", "#cf7997", "#ad6695"];
  for (let i = 0; i < colors.length; i++) {
    ctx.fillStyle = colors[i];
    for (let x = 0; x < WIDTH; x++) {
      const phase = (x / WIDTH) * Math.PI * 2 + i * 4;
      const ridge = Math.sin(phase * 2) * 8 + Math.cos(phase * 7) * 5 + Math.sin(phase * 16) * 2;
      ctx.fillRect(x, 183 + i * 11 + Math.round(ridge), 1, 118);
    }
    if (i === 0) continue;
    for (let x = 0; x < WIDTH; x += 5 + random(6)) {
      const top = 178 + i * 12 - random(22);
      ctx.fillRect(x, top, 5 + random(12), 68);
      if (random(3) === 0) ctx.fillRect(x + 2, top - 7, 3, 10);
    }
  }
}

function tower(ctx: Paint, x: number, y: number) {
  ctx.save();
  ctx.translate(x, y);
  for (const [width, top, height] of [[22, 38, 67], [26, 34, 5], [20, 20, 14],
    [24, 17, 3], [12, 9, 8], [14, 7, 2], [6, 2, 5], [2, -8, 10]]) {
    ctx.fillStyle = "#794784";
    ctx.fillRect(-width / 2, top, width, height);
    ctx.fillStyle = "#af628a";
    ctx.fillRect(width / 2 - Math.ceil(width / 3), top, Math.ceil(width / 3), height);
    ctx.fillStyle = "#ffbc87";
    ctx.fillRect(-width / 2, top, width, 1);
  }
  for (const dx of [-8, -2, 5]) {
    ctx.fillStyle = "#523573";
    ctx.fillRect(dx, 23, 4, 10);
    ctx.fillRect(dx + 1, 22, 2, 12);
    ctx.fillStyle = "#ffbd80";
    ctx.fillRect(dx + 1, 26, 2, 6);
  }
  for (let top = 43; top < 91; top += 9) {
    ctx.fillStyle = "#5b417c";
    ctx.fillRect(-6, top, 2, 5);
    ctx.fillRect(-1, top, 2, 5);
    ctx.fillRect(4, top, 2, 5);
  }
  ctx.fillStyle = "#ffe09b";
  ctx.fillRect(1, -8, 7, 3);
  ctx.restore();
}

function houses(ctx: Paint, near: boolean) {
  const random = randomSource(near ? 54 : 31);
  const walls = near ? ["#343064", "#3b3061", "#222451"] : ["#704682", "#844d86", "#855387"];
  const side = near ? "#4c356e" : "#a56388";
  const roof = near ? "#201a43" : "#593575";
  if (!near) {
    tower(ctx, 48, 119);
    tower(ctx, 390, 142);
  }
  for (let x = 0; x < WIDTH;) {
    const w = 12 + random(23);
    const y = (near ? 247 : 219) - random(near ? 29 : 28);
    ctx.fillStyle = walls[random(3)];
    ctx.fillRect(x, y, w, HEIGHT - y);
    ctx.fillStyle = side;
    ctx.fillRect(x, y, Math.ceil(w / 3), HEIGHT - y);
    ctx.fillStyle = roof;
    ctx.fillRect(x - 1, y - 3, w + 2, 5);
    ctx.fillRect(x + 2, y - 7, 5, 6);
    if (random(3) === 0) {
      for (let j = 0; j < 5; j++) ctx.fillRect(x + j * 2, y - 3 - j * 2, w - j * 4, 2);
    } else {
      ctx.fillRect(x + w - 5, y - 10, 2, 11);
      ctx.fillRect(x + w - 6, y - 11, 4, 2);
    }
    ctx.fillStyle = near ? "#b95e89" : "#e28993";
    ctx.fillRect(x, y - 3, w, 1);
    for (let row = y + 6; row < HEIGHT; row += 9) {
      for (let dx = 3; dx < w - 3; dx += 6) {
        ctx.fillStyle = random(4) === 0 ? "#ffe39b" : random(3) === 0 ? "#ff9c70" : roof;
        ctx.fillRect(x + dx, row, 3, 4);
      }
    }
    x += w;
  }
  if (!near) return;
  for (let x = 10; x < WIDTH; x += 120) {
    ctx.fillStyle = "#211d42";
    ctx.fillRect(x, 197, 4, 64);
    ctx.fillRect(x - 5, 201, 15, 3);
    ctx.fillRect(x - 3, 198, 2, 3);
    ctx.fillRect(x + 6, 198, 2, 3);
    for (let dx = 0; dx < 120; dx++) {
      const drop = Math.round(Math.sin(Math.PI * dx / 120) * 19);
      ctx.fillStyle = "#30204d";
      ctx.fillRect((x + dx) % WIDTH, 202 + drop, 1, 1);
      if (dx % 12 === 5) {
        ctx.fillStyle = "#ffa469";
        ctx.fillRect((x + dx) % WIDTH, 203 + drop, 2, 2);
        ctx.fillStyle = "#ffea99";
        ctx.fillRect((x + dx) % WIDTH, 203 + drop, 1, 1);
      }
    }
  }
}

export function makeSkyline() {
  const background = layer(sky);
  const layers = [
    { image: layer(clouds), speed: .06 },
    { image: layer(distance), speed: .11 },
    { image: layer(ctx => houses(ctx, false)), speed: .24 },
    { image: layer(ctx => houses(ctx, true)), speed: .50 },
  ];

  return (ctx: Paint, scroll: number, time: number) => {
    ctx.drawImage(background, 0, 0);
    for (const { image, speed } of layers) {
      const dx = Math.floor((scroll * speed + (speed === .06 ? time * 1.5 : 0)) % WIDTH);
      ctx.drawImage(image, -dx, 0);
      if (dx) ctx.drawImage(image, WIDTH - dx, 0);
    }
  };
}
