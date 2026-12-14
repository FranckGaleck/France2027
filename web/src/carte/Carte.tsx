import { useEffect, useMemo, useRef, useState } from "preact/hooks";
import { Camera } from "./camera";
import { arrondi100, formaterFoyers, formaterNombre, formaterRevenu, type AgregatTerritoire, type ResultatCalque, type SourceCalque } from "./calque";
import { englobantTerre } from "./cases";
import { construireEchelle, css, RAMPE_BLEUE, type Echelle, type Rgb } from "./couleurs";
import { chargerCarte, type CarteDonnees } from "./donnees";
import { dessiner, preparerRendu, type PreparationRendu } from "./rendu";
import { TEXTES } from "./textes";
import "./carte.css";

export interface Survol {
  /** Position de l'infobulle en pixels, relative au conteneur. */
  px: number;
  py: number;
  /** Indice du territoire (français), ou -1 pour un pays voisin. */
  territoire: number;
  /** Nom d'un encart outre-mer ou d'un pays voisin. */
  detail: string | null;
}

export interface PropsCarte {
  source: SourceCalque;
}

type EtatCarte = { etat: "chargement" } | { etat: "erreur"; message: string } | { etat: "pret"; carte: CarteDonnees };

const PAS_ZOOM = 1.25;

/** Valeur du calque d'un territoire, ou null si le calque est indisponible ou le territoire sans foyer. */
function valeurDe(calque: ResultatCalque, id: string): AgregatTerritoire | null {
  return calque.etat === "ok" ? (calque.valeurs.get(id) ?? null) : null;
}

export function Carte({ source }: PropsCarte) {
  const [carteEtat, setCarteEtat] = useState<EtatCarte>({ etat: "chargement" });
  const [calque, setCalque] = useState<ResultatCalque | null>(null);

  useEffect(() => {
    let actif = true;
    chargerCarte().then(
      (carte) => {
        if (actif) setCarteEtat({ etat: "pret", carte });
      },
      (erreur: unknown) => {
        if (actif) setCarteEtat({ etat: "erreur", message: erreur instanceof Error ? erreur.message : String(erreur) });
      },
    );
    source.lire().then(
      (r) => {
        if (actif) setCalque(r);
      },
      (erreur: unknown) => {
        if (actif) setCalque({ etat: "indisponible", raison: erreur instanceof Error ? erreur.message : String(erreur) });
      },
    );
    return () => {
      actif = false;
    };
  }, [source]);

  return (
    <section class="carte" aria-label={TEXTES.carteTitre}>
      <div class="carte__zone">
        {carteEtat.etat === "chargement" && <p class="carte__message">{TEXTES.chargement}</p>}
        {carteEtat.etat === "erreur" && (
          <p class="carte__message" role="alert">
            {TEXTES.erreurCarte} ({carteEtat.message})
          </p>
        )}
        {carteEtat.etat === "pret" && <ToileCarte carte={carteEtat.carte} calque={calque} />}
      </div>
      <Legende carte={carteEtat.etat === "pret" ? carteEtat.carte : null} calque={calque} />
    </section>
  );
}

function ToileCarte({ carte, calque }: { carte: CarteDonnees; calque: ResultatCalque | null }) {
  const conteneur = useRef<HTMLDivElement>(null);
  const toile = useRef<HTMLCanvasElement>(null);
  const prep = useMemo<PreparationRendu>(() => preparerRendu(carte), [carte]);
  const [survol, setSurvol] = useState<Survol | null>(null);
  const dessinRef = useRef<{ demander: () => void; zoom: (facteur: number) => void; reinitialiser: () => void } | null>(null);
  const survolIndice = useRef(-1);

  const couleurs = useMemo(() => {
    const ech: Echelle | null =
      calque?.etat === "ok"
        ? construireEchelle(
            carte.territoires.flatMap((t) => {
              const v = valeurDe(calque, t.id)?.revenuApresIrMedianEuros;
              return v == null ? [] : [v];
            }),
          )
        : null;
    const cols: (Rgb | null)[] = carte.territoires.map((t) => {
      const v = calque ? valeurDe(calque, t.id)?.revenuApresIrMedianEuros : null;
      return ech && v != null ? ech.couleur(v) : null;
    });
    return cols;
  }, [carte, calque]);
  const couleursRef = useRef(couleurs);
  couleursRef.current = couleurs;

  // Un changement de couleurs redemande un dessin.
  useEffect(() => {
    dessinRef.current?.demander();
  }, [couleurs]);

  useEffect(() => {
    const zone = conteneur.current;
    const canvas = toile.current;
    const ctx = canvas?.getContext("2d");
    if (!zone || !canvas || !ctx) return;

    const camera = new Camera(carte.grille.largeur, carte.grille.hauteur);
    const terre = englobantTerre(carte, prep.grille);
    let dpr = 1;
    let ajustee = false;
    let rafId = 0;
    let dernier = 0;
    let dessins = 0;

    const dessinerImage = (): void => {
      dessiner(ctx, prep, { camera, dpr, couleurs: couleursRef.current, survol: survolIndice.current });
      dessins += 1;
      canvas.dataset["dessins"] = String(dessins);
    };
    const image = (t: number): void => {
      rafId = 0;
      const dt = dernier ? (t - dernier) / 1000 : 0;
      dernier = t;
      const bouge = camera.step(dt);
      dessinerImage();
      if (bouge) rafId = requestAnimationFrame(image);
      else dernier = 0;
    };
    const demander = (): void => {
      if (!rafId) rafId = requestAnimationFrame(image);
    };
    const reinitialiser = (): void => {
      if (camera.fit(terre.x0, terre.y0, terre.x1, terre.y1)) ajustee = true;
      demander();
    };
    const redimensionner = (): void => {
      const r = zone.getBoundingClientRect();
      dpr = window.devicePixelRatio || 1;
      canvas.width = Math.max(1, Math.round(r.width * dpr));
      canvas.height = Math.max(1, Math.round(r.height * dpr));
      camera.resize(r.width, r.height);
      if (!ajustee) reinitialiser();
      else {
        camera.clamp();
        demander();
      }
    };
    const observateur = new ResizeObserver(redimensionner);
    observateur.observe(zone);
    redimensionner();

    const zoom = (facteur: number): void => {
      camera.zoomBy(camera.w / 2, camera.h / 2, facteur);
      demander();
    };
    dessinRef.current = { demander, zoom, reinitialiser };

    const position = (e: PointerEvent | WheelEvent): [number, number] => {
      const r = canvas.getBoundingClientRect();
      return [e.clientX - r.left, e.clientY - r.top];
    };

    const identifier = (sx: number, sy: number): Survol | null => {
      const [wx, wy] = camera.toWorld(sx, sy);
      const i = prep.grille.cellAt(wx, wy);
      if (i < 0) return null;
      const pays = carte.casesPays[i] ?? -1;
      if (pays < 0) return null;
      const t = carte.casesTerritoire[i] ?? -1;
      if (t >= 0) {
        const encart = carte.encarts.find((e) => wx >= e.cadre[0] && wx <= e.cadre[2] && wy >= e.cadre[1] && wy <= e.cadre[3]);
        return { px: sx, py: sy, territoire: t, detail: encart?.nom ?? null };
      }
      return { px: sx, py: sy, territoire: -1, detail: carte.pays[pays]?.nom ?? null };
    };

    let glissement: { id: number; x: number; y: number; vx: number; vy: number; t: number } | null = null;
    const auSurvol = (e: PointerEvent): void => {
      const [sx, sy] = position(e);
      const s = identifier(sx, sy);
      setSurvol(s);
      const nouveau = s ? s.territoire : -1;
      if (nouveau !== survolIndice.current) {
        survolIndice.current = nouveau;
        demander();
      }
    };
    const onDown = (e: PointerEvent): void => {
      canvas.setPointerCapture(e.pointerId);
      camera.stop();
      glissement = { id: e.pointerId, x: e.clientX, y: e.clientY, vx: 0, vy: 0, t: e.timeStamp };
    };
    const onMove = (e: PointerEvent): void => {
      if (glissement?.id === e.pointerId) {
        const dx = e.clientX - glissement.x;
        const dy = e.clientY - glissement.y;
        const dt = Math.max(1, e.timeStamp - glissement.t) / 1000;
        glissement.vx = 0.6 * glissement.vx + 0.4 * (dx / dt);
        glissement.vy = 0.6 * glissement.vy + 0.4 * (dy / dt);
        glissement.x = e.clientX;
        glissement.y = e.clientY;
        glissement.t = e.timeStamp;
        camera.panBy(dx, dy);
        setSurvol(null);
        survolIndice.current = -1;
        demander();
      } else auSurvol(e);
    };
    const onUp = (e: PointerEvent): void => {
      if (glissement?.id !== e.pointerId) return;
      const attente = e.timeStamp - glissement.t;
      if (attente < 80 && camera.glideFrom(glissement.vx, glissement.vy)) demander();
      glissement = null;
    };
    const onLeave = (): void => {
      if (glissement) return;
      setSurvol(null);
      if (survolIndice.current !== -1) {
        survolIndice.current = -1;
        demander();
      }
    };
    const onWheel = (e: WheelEvent): void => {
      e.preventDefault();
      const [sx, sy] = position(e);
      const unite = e.deltaMode === 1 ? 33 : 1;
      camera.zoomBy(sx, sy, 1.0015 ** (-e.deltaY * unite));
      demander();
    };
    const touches: Record<string, [number, number]> = {
      ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1],
    };
    const VITESSE = 600;
    const onKeyDown = (e: KeyboardEvent): void => {
      const d = touches[e.key];
      if (d) {
        camera.pan.x = d[0] * VITESSE;
        camera.pan.y = d[1] * VITESSE;
        e.preventDefault();
        demander();
      } else if (e.key === "+" || e.key === "=") zoom(PAS_ZOOM);
      else if (e.key === "-") zoom(1 / PAS_ZOOM);
    };
    const onKeyUp = (e: KeyboardEvent): void => {
      if (touches[e.key]) {
        camera.pan.x = 0;
        camera.pan.y = 0;
      }
    };
    canvas.addEventListener("pointerdown", onDown);
    canvas.addEventListener("pointermove", onMove);
    canvas.addEventListener("pointerup", onUp);
    canvas.addEventListener("pointercancel", onUp);
    canvas.addEventListener("pointerleave", onLeave);
    canvas.addEventListener("wheel", onWheel, { passive: false });
    canvas.addEventListener("keydown", onKeyDown);
    canvas.addEventListener("keyup", onKeyUp);

    return () => {
      observateur.disconnect();
      if (rafId) cancelAnimationFrame(rafId);
      canvas.removeEventListener("pointerdown", onDown);
      canvas.removeEventListener("pointermove", onMove);
      canvas.removeEventListener("pointerup", onUp);
      canvas.removeEventListener("pointercancel", onUp);
      canvas.removeEventListener("pointerleave", onLeave);
      canvas.removeEventListener("wheel", onWheel);
      canvas.removeEventListener("keydown", onKeyDown);
      canvas.removeEventListener("keyup", onKeyUp);
      dessinRef.current = null;
    };
  }, [carte, prep]);

  return (
    <div class="carte__conteneur" ref={conteneur}>
      <canvas
        ref={toile}
        class="carte__canvas"
        tabIndex={0}
        role="img"
        aria-label={TEXTES.canvasEtiquette}
        data-testid="carte-canvas"
      />
      <div class="carte__commandes">
        <button type="button" aria-label={TEXTES.zoomAvant} onClick={() => dessinRef.current?.zoom(PAS_ZOOM)}>+</button>
        <button type="button" aria-label={TEXTES.zoomArriere} onClick={() => dessinRef.current?.zoom(1 / PAS_ZOOM)}>−</button>
        <button type="button" aria-label={TEXTES.vueEnsemble} onClick={() => dessinRef.current?.reinitialiser()}>⌂</button>
      </div>
      {calque?.etat === "indisponible" && (
        <p class="carte__bandeau" role="status" data-testid="carte-indisponible">
          {TEXTES.indisponible}
        </p>
      )}
      {survol && <InfoBulle carte={carte} calque={calque} survol={survol} />}
    </div>
  );
}

export function contenuInfoBulle(carte: CarteDonnees, calque: ResultatCalque | null, survol: Pick<Survol, "territoire" | "detail">) {
  if (survol.territoire < 0) return { titre: survol.detail ?? "", lignes: [TEXTES.paysVoisin] };
  const t = carte.territoires[survol.territoire];
  if (!t) return { titre: "", lignes: [] };
  const lignes: string[] = [];
  if (t.outreMer && survol.detail) lignes.push(`${survol.detail} — ${TEXTES.outreMerAgrege}`);
  const v = calque ? valeurDe(calque, t.id) : null;
  if (!v) lignes.push(TEXTES.survolIndisponible);
  else {
    lignes.push(
      v.revenuApresIrMedianEuros === null ? TEXTES.medianeSansFoyer : `${TEXTES.statistique} : ${formaterRevenu(v.revenuApresIrMedianEuros)}`,
      formaterFoyers(v.foyersSynthetiques),
      `${TEXTES.source} ${TEXTES.ficheNom}`,
    );
  }
  return { titre: t.nom, lignes };
}

function InfoBulle({ carte, calque, survol }: { carte: CarteDonnees; calque: ResultatCalque | null; survol: Survol }) {
  const { titre, lignes } = contenuInfoBulle(carte, calque, survol);
  return (
    <div class="carte__infobulle" role="tooltip" style={{ left: `${String(survol.px + 14)}px`, top: `${String(survol.py + 14)}px` }}>
      <strong>{titre}</strong>
      {lignes.map((l) => (
        <div key={l}>{l}</div>
      ))}
    </div>
  );
}

function Legende({ carte, calque }: { carte: CarteDonnees | null; calque: ResultatCalque | null }) {
  const lignes = useMemo(() => {
    if (!carte || calque?.etat !== "ok") return [];
    return carte.territoires.map((t) => ({ t, v: valeurDe(calque, t.id) }));
  }, [carte, calque]);
  const echelle = useMemo(
    () => (calque?.etat === "ok" ? construireEchelle(lignes.flatMap(({ v }) => (v?.revenuApresIrMedianEuros == null ? [] : [v.revenuApresIrMedianEuros]))) : null),
    [calque, lignes],
  );
  const degrade = `linear-gradient(to right, ${RAMPE_BLEUE.map(css).join(", ")})`;
  return (
    <aside class="carte__legende" aria-label="Légende">
      <h2>{TEXTES.calqueTitre}</h2>
      <p class="carte__soustitre">{TEXTES.calqueSousTitre}</p>
      <details class="carte__biais">
        <summary>{TEXTES.biaisTitre}</summary>
        <ul>
          {TEXTES.biais.map((b) => (
            <li key={b}>{b}</li>
          ))}
        </ul>
      </details>
      {calque?.etat === "ok" && echelle ? (
        <div>
          <p>
            {TEXTES.statistique}, {TEXTES.unite}, {TEXTES.arrondi},{" "}
            {calque.millesime === null ? TEXTES.millesimeInconnu : `${TEXTES.millesime} ${String(calque.millesime)}`}
          </p>
          <div class="carte__echelle" style={{ background: degrade }} data-testid="legende-echelle" />
          <div class="carte__bornes">
            <span title={TEXTES.legendeBas}>{formaterNombre(arrondi100(echelle.min))}</span>
            <span title={TEXTES.legendeHaut}>{formaterNombre(arrondi100(echelle.max))}</span>
          </div>
          <p class="carte__precision" data-testid="legende-precision">{TEXTES.precision}</p>
        </div>
      ) : calque ? (
        <div class="carte__indispo" data-testid="legende-indisponible">
          <strong>{TEXTES.indisponible}</strong>
          <p>{TEXTES.indisponibleDetail}</p>
          {calque.etat === "indisponible" && <p class="carte__raison">({calque.raison})</p>}
        </div>
      ) : null}
      <p class="carte__source">
        {TEXTES.source}{" "}
        <a href={TEXTES.ficheLien}>
          {TEXTES.ficheNom}
        </a>
      </p>
      {lignes.length > 0 && (
        <details>
          <summary>{TEXTES.tableauTitre}</summary>
          <table>
            <thead>
              <tr>
                <th scope="col">{TEXTES.colRegion}</th>
                <th scope="col">{TEXTES.colValeur}</th>
                <th scope="col">{TEXTES.colFoyers}</th>
              </tr>
            </thead>
            <tbody>
              {lignes.map(({ t, v }) => (
                <tr key={t.id}>
                  <th scope="row">{t.nom}</th>
                  <td>{v?.revenuApresIrMedianEuros == null ? "–" : formaterNombre(arrondi100(v.revenuApresIrMedianEuros))}</td>
                  <td>{v ? formaterNombre(v.foyersSynthetiques) : "–"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </details>
      )}
      <p class="carte__aide">{TEXTES.aideDeplacement}</p>
    </aside>
  );
}
