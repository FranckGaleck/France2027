// Bloc « Votre carte de fin » de l'écran de fin (docs/ux/j1-carte-de-fin.md §7 à §10 ; maquette 23 ; ADR 0010,
// points 2.4 à 2.6).
//
// - Les deux PNG sont générés dès l'ouverture (Safari n'accepte partage et copie que dans le geste du joueur) ; avant,
//   une boîte grise de même proportion, « Carte en préparation », sans animation.
// - Aperçu : un élément `<img>` par format (clé), marqué `data-etat="pret"` à son événement `load` seulement ; avant,
//   ses dimensions peuvent valoir 0 × 0 (observé sous Chromium en CI au changement de format). Une image qui ne se
//   décode pas bascule sur le repli texte.
// - Actions selon les capacités de `Hote.partage` : un bouton dont la capacité manque n'est pas affiché.
// - Retours annoncés (région polie), visibles 5 s au moins. Rien n'est envoyé : l'image est créée sur l'appareil.
// - Repli (police ou canvas refusés) : contenu de la carte en texte, et « Copier le texte ».
// - Lien de défi : fourni par `web/src/partage/` (J1-DIF-2) ; tant qu'il manque, le bloc n'affiche que le code.

import { useEffect, useRef, useState } from "preact/hooks";
import type { Partage } from "../../hote";
import { t } from "../../i18n/t";
import { dessinerCarte, policesPretes } from "./dessin";
import { type FormatCarte, type ModeleCarte, nomDeFichier, texteAColler } from "./modele";

export interface LienDefi {
  /** Lien avec le bilan annoncé (`BILAN_V1`). */
  readonly avecBilan: string;
  /** Lien avec le code seul. */
  readonly codeSeul: string;
}

export interface ProprietesBlocCarte {
  readonly modele: ModeleCarte;
  readonly partage: Partage;
  /** `web/src/partage/` (J1-DIF-2) ; `null` tant qu'il n'existe pas. */
  readonly lien: LienDefi | null;
  /** Télémétrie `carte_partagee` (ADR 0010, point 5) : moyen seulement, aucun contenu. */
  readonly surPartage?: (format: FormatCarte, moyen: string) => void;
  /** Génération des images (remplaçable dans les tests). */
  readonly dessiner?: (m: ModeleCarte, f: FormatCarte) => Promise<Blob>;
}

type Etat = "preparation" | "pret" | "echec";

const DUREE_RETOUR = 6000;

/** Télécharge un Blob par un lien temporaire (pas de réseau : URL `blob:` locale). */
function telecharger(png: Blob, nom: string): void {
  const url = URL.createObjectURL(png);
  const a = document.createElement("a");
  a.href = url;
  a.download = nom;
  document.body.append(a);
  a.click();
  a.remove();
  setTimeout(() => {
    URL.revokeObjectURL(url);
  }, 1000);
}

export function BlocCarte(props: ProprietesBlocCarte) {
  const { modele, partage } = props;
  const [format, setFormat] = useState<FormatCarte>("carre");
  const [etat, setEtat] = useState<Etat>("preparation");
  const [apercus, setApercus] = useState<Partial<Record<FormatCarte, string>>>({});
  /** URL de l'aperçu dont l'événement `load` est arrivé. */
  const [charge, setCharge] = useState<string | null>(null);
  const [retour, setRetour] = useState("");
  const [joindre, setJoindre] = useState(true);
  const images = useRef<Partial<Record<FormatCarte, Promise<Blob>>>>({});
  const pngs = useRef<Partial<Record<FormatCarte, Blob>>>({});
  const minuterie = useRef<ReturnType<typeof setTimeout> | null>(null);
  const capacites = partage.capacites();

  // Génération anticipée des deux formats, dès l'ouverture.
  useEffect(() => {
    const vie = { vivant: true };
    const urls: string[] = [];
    const dessiner = props.dessiner ?? dessinerCarte;
    // Nouveau modèle : les aperçus du précédent sont révoqués au nettoyage, ils ne doivent plus être affichés.
    setApercus({});
    setCharge(null);
    setEtat("preparation");
    void (async () => {
      if (!(await policesPretes())) {
        if (vie.vivant) setEtat("echec");
        return;
      }
      try {
        for (const f of ["carre", "vertical"] as const) {
          const p = dessiner(modele, f);
          images.current[f] = p;
          const blob = await p;
          pngs.current[f] = blob;
          const url = URL.createObjectURL(blob);
          urls.push(url);
          if (vie.vivant) setApercus((a) => ({ ...a, [f]: url }));
        }
        if (vie.vivant) setEtat("pret");
      } catch {
        if (vie.vivant) setEtat("echec");
      }
    })();
    return () => {
      vie.vivant = false;
      for (const u of urls) URL.revokeObjectURL(u);
    };
  }, [modele]);

  const annoncer = (texte: string): void => {
    setRetour(texte);
    if (minuterie.current !== null) clearTimeout(minuterie.current);
    minuterie.current = setTimeout(() => {
      setRetour("");
    }, DUREE_RETOUR);
  };

  const copierTexte = async (texte: string, ok: string, moyen: string): Promise<void> => {
    const r = await partage.copierTexte(texte);
    annoncer(r === "fait" ? ok : t("fin_demo.copie_impossible"));
    if (r === "fait") props.surPartage?.(format, moyen);
  };

  const lien = props.lien === null ? null : joindre ? props.lien.avecBilan : props.lien.codeSeul;
  const image = images.current[format];
  const png = pngs.current[format];
  const nom = nomDeFichier(modele, format);
  const apercu = apercus[format];

  return (
    <section class="cf-bloc" aria-labelledby="cf-titre" data-testid="carte-de-fin">
      <h2 id="cf-titre">{t("fin_demo.carte.titre")}</h2>
      <div class="cf-grille">
        <div class={`cf-apercu ${format}`}>
          {etat === "echec" ? (
            <div class="cf-repli" data-etat="echec">
              <p>{t("fin_demo.carte.echec")}</p>
              <p class="cf-accroche">{modele.accroche}</p>
              <p>{modele.alt}</p>
            </div>
          ) : apercu === undefined ? (
            <div class="cf-preparation" data-etat="preparation">
              {t("fin_demo.carte.preparation")}
            </div>
          ) : (
            <img
              key={format}
              src={apercu}
              alt={modele.alt}
              data-etat={charge === apercu ? "pret" : "chargement"}
              data-format={format}
              onLoad={() => {
                setCharge(apercu);
              }}
              onError={() => {
                setEtat("echec");
              }}
            />
          )}
        </div>
        <div class="cf-actions">
          <div class="cf-formats" role="radiogroup" aria-label={t("fin_demo.carte.format")}>
            {(["carre", "vertical"] as const).map((f) => (
              <label key={f} class={format === f ? "actif" : ""}>
                <input
                  type="radio"
                  name="cf-format"
                  value={f}
                  checked={format === f}
                  onChange={() => {
                    setFormat(f);
                  }}
                />
                {f === "carre" ? t("fin_demo.carte.carre") : t("fin_demo.carte.vertical")}
              </label>
            ))}
          </div>
          <p class="cf-boutons">
            {etat === "pret" && png !== undefined && capacites.partagerFichiers && (
              <button
                type="button"
                class="ux-bouton principal"
                onClick={() => {
                  // Appel synchrone dans le geste (Safari) : le PNG est déjà en mémoire.
                  void partage
                    .partager({ fichiers: [new File([png], nom, { type: "image/png" })], texte: texteAColler(modele, lien) })
                    .then((r) => {
                      if (r === "fait") props.surPartage?.(format, "partager");
                    });
                }}
              >
                {t("fin_demo.carte.partager")}
              </button>
            )}
            {etat === "pret" && png !== undefined && (
              <button
                type="button"
                class={capacites.partagerFichiers ? "ux-bouton" : "ux-bouton principal"}
                onClick={() => {
                  telecharger(png, nom);
                  annoncer(t("fin_demo.carte.telecharge", { fichier: nom }));
                  props.surPartage?.(format, "telecharger");
                }}
              >
                {t("fin_demo.carte.telecharger")}
              </button>
            )}
            {etat === "pret" && image !== undefined && capacites.copierImage && (
              <button
                type="button"
                class="ux-bouton"
                onClick={() => {
                  void partage.copierImage(image).then((r) => {
                    annoncer(r === "fait" ? t("fin_demo.carte.image_copiee") : t("fin_demo.copie_impossible"));
                    if (r === "fait") props.surPartage?.(format, "copier");
                  });
                }}
              >
                {t("fin_demo.carte.copier_image")}
              </button>
            )}
            {capacites.copierTexte && (
              <>
                <button
                  type="button"
                  class="ux-bouton"
                  onClick={() => void copierTexte(texteAColler(modele, lien), t("fin_demo.carte.texte_copie"), "copier_texte")}
                >
                  {t("fin_demo.carte.copier_texte")}
                </button>
                <button
                  type="button"
                  class="ux-bouton"
                  onClick={() => void copierTexte(modele.alt, t("fin_demo.carte.description_copiee"), "copier_description")}
                >
                  {t("fin_demo.carte.copier_description")}
                </button>
              </>
            )}
          </p>
          <p class="cf-retour" role="status" aria-live="polite">
            {retour}
          </p>
          <p class="cf-secondaire">{t("fin_demo.carte.rien_envoye")}</p>
          {props.lien !== null && (
            <div class="cf-lien">
              <h3>{t("fin_demo.carte.lien_titre")}</h3>
              <p>{t("fin_demo.carte.lien_intro")}</p>
              <label class="cf-case">
                <input
                  type="checkbox"
                  checked={joindre}
                  onChange={(e) => {
                    setJoindre(e.currentTarget.checked);
                  }}
                />
                {t("fin_demo.carte.lien_joindre")}
              </label>
              <p class="cf-secondaire">{joindre ? t("fin_demo.carte.lien_contenu") : t("fin_demo.carte.lien_contenu_code")}</p>
              {capacites.copierTexte && lien !== null && (
                <button
                  type="button"
                  class="ux-bouton"
                  onClick={() => void copierTexte(lien, t("fin_demo.carte.lien_copie"), "copier_lien")}
                >
                  {t("fin_demo.carte.lien_copier")}
                </button>
              )}
            </div>
          )}
        </div>
      </div>
    </section>
  );
}
