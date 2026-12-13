// Port TypeScript de third_party/europe-civilization/web/js/camera.js (licence MIT, voir hex.ts).
// Caméra 2D sur la carte : écran = (monde − centre) × échelle + fenêtre/2. Unités du monde : unités de carte
// (1 unité = 0,4 km). Conservés : zoom amorti autour d'un point d'ancrage, déplacement au clavier, élan après un
// lancer, bornes de la vue. Retirés : vol animé vers un point (flyTo), inutile au J0.
//
// Math.exp et Math.log servent ici à des amortissements d'animation d'affichage ; la règle du déterminisme
// (AGENTS.md) vise le moteur, pas le rendu.

// Élan après un lancer : la vue garde la vitesse du doigt et ralentit exponentiellement.
const GLIDE_TAU = 0.35;
const GLIDE_MIN = 120;
const GLIDE_MAX = 3200;
const GLIDE_STOP = 20;

interface CibleZoom {
  scale: number;
  sx: number;
  sy: number;
}

export class Camera {
  x: number;
  y: number;
  /** Pixels écran par unité de carte. */
  scale = 1;
  /** Échelle de la dernière vue d'ensemble (fit). */
  fitScale = 1;
  w = 1;
  h = 1;
  minScale = 0.05;
  maxScale = 6;
  zoomTarget: CibleZoom | null = null;
  pan = { x: 0, y: 0 };
  glide: { vx: number; vy: number } | null = null;

  constructor(
    readonly worldW: number,
    readonly worldH: number,
  ) {
    this.x = worldW / 2;
    this.y = worldH / 2;
  }

  resize(w: number, h: number): void {
    this.w = w;
    this.h = h;
  }

  /** Cadre le rectangle. Renvoie false (sans rien changer) si la fenêtre est trop petite pour être réelle. */
  fit(x0: number, y0: number, x1: number, y1: number, pad = 24): boolean {
    if (!(this.w > 2 * pad + 20 && this.h > 2 * pad + 20)) return false;
    const s = Math.min((this.w - 2 * pad) / (x1 - x0), (this.h - 2 * pad) / (y1 - y0));
    if (!(s > 0) || !Number.isFinite(s)) return false;
    this.scale = s;
    this.fitScale = s;
    this.minScale = s * 0.6;
    this.maxScale = s * 40;
    this.x = (x0 + x1) / 2;
    this.y = (y0 + y1) / 2;
    this.stop();
    return true;
  }

  toScreen(x: number, y: number): [number, number] {
    return [(x - this.x) * this.scale + this.w / 2, (y - this.y) * this.scale + this.h / 2];
  }

  toWorld(sx: number, sy: number): [number, number] {
    return [(sx - this.w / 2) / this.scale + this.x, (sy - this.h / 2) / this.scale + this.y];
  }

  clampScale(s: number): number {
    return Math.min(this.maxScale, Math.max(this.minScale, Math.max(1e-4, s)));
  }

  /** Zoom immédiat qui garde fixe le point du monde sous (sx, sy). */
  zoomAt(sx: number, sy: number, factor: number): void {
    const [wx, wy] = this.toWorld(sx, sy);
    this.scale = this.clampScale(this.scale * factor);
    const [nx, ny] = this.toWorld(sx, sy);
    this.x += wx - nx;
    this.y += wy - ny;
    this.clamp();
  }

  /** Zoom amorti : les facteurs s'accumulent dans une cible que step() approche. */
  zoomBy(sx: number, sy: number, factor: number): void {
    this.glide = null;
    const base = this.zoomTarget ? this.zoomTarget.scale : this.scale;
    this.zoomTarget = { scale: this.clampScale(base * factor), sx, sy };
  }

  panBy(dx: number, dy: number): void {
    this.glide = null;
    this.x -= dx / this.scale;
    this.y -= dy / this.scale;
    this.clamp();
  }

  /** Continue sur sa lancée après un glissement relâché à (vx, vy) pixels par seconde. */
  glideFrom(vx: number, vy: number): boolean {
    const v = Math.hypot(vx, vy);
    if (!(v >= GLIDE_MIN)) return false;
    const k = Math.min(1, GLIDE_MAX / v);
    this.glide = { vx: vx * k, vy: vy * k };
    return true;
  }

  stop(): void {
    this.zoomTarget = null;
    this.glide = null;
  }

  get moving(): boolean {
    return !!(this.zoomTarget || this.glide || this.pan.x || this.pan.y);
  }

  /** Avance les animations de dt secondes. Renvoie true tant que quelque chose bouge. */
  step(dtSecondes: number): boolean {
    const dt = Math.min(1, Math.max(0, dtSecondes));
    if (this.pan.x || this.pan.y) {
      const pdt = Math.min(0.1, dt);
      this.x += (this.pan.x * pdt) / this.scale;
      this.y += (this.pan.y * pdt) / this.scale;
      this.clamp();
    }
    if (this.glide) {
      const g = this.glide;
      const gdt = Math.min(0.05, dt);
      this.x -= (g.vx * gdt) / this.scale;
      this.y -= (g.vy * gdt) / this.scale;
      this.clamp();
      const decay = Math.exp(-gdt / GLIDE_TAU);
      g.vx *= decay;
      g.vy *= decay;
      if (Math.hypot(g.vx, g.vy) < GLIDE_STOP) this.glide = null;
    }
    if (this.zoomTarget) {
      const z = this.zoomTarget;
      const k = 1 - Math.exp(-dt * 14);
      const ratio = z.scale / this.scale;
      if (Math.abs(Math.log(ratio)) < 0.002) {
        this.zoomAt(z.sx, z.sy, ratio);
        this.zoomTarget = null;
      } else this.zoomAt(z.sx, z.sy, ratio ** k);
    }
    return this.moving;
  }

  /** La vue reste sur la carte ; plus large que la carte, elle garde un peu de jeu (12 % de la demi-vue). */
  clamp(): void {
    const hw = this.w / 2 / this.scale;
    const hh = this.h / 2 / this.scale;
    const borne = (c: number, demi: number, taille: number): number => {
      if (taille > 2 * demi) return Math.min(taille - demi, Math.max(demi, c));
      const jeu = 0.12 * demi;
      return Math.min(demi + jeu, Math.max(taille - demi - jeu, c));
    };
    this.x = borne(this.x, hw, this.worldW);
    this.y = borne(this.y, hh, this.worldH);
  }

  view(): { x0: number; y0: number; x1: number; y1: number } {
    const [x0, y0] = this.toWorld(0, 0);
    const [x1, y1] = this.toWorld(this.w, this.h);
    return { x0, y0, x1, y1 };
  }
}
