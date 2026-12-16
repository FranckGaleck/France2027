// Vitrine de test des composants de dev-ux (J1-DX1), servie avec le build comme `banc.html` : elle rend chaque
// composant sur les FIXTURES de `fin/fixtures.ts` (valeurs fictives d'affichage), pour les tests Playwright et les
// captures, tant que le moteur ne publie pas la révélation d'A7, `depuis_lancement` et les faits. Elle ne lance pas le
// moteur. Choix par le fragment de l'adresse : #revelation, #revelation-sans-d9, #fin, #une, #bulle.

import { render } from "preact";
import { useState } from "preact/hooks";
import { modeleCarte } from "../../fin/carte/modele";
import { configurationFin } from "../../fin/configuration";
import { EcranFin } from "../../fin/EcranFin";
import {
  FIXTURE_CALENDRIER,
  FIXTURE_DEPUIS_LANCEMENT,
  FIXTURE_FAITS,
  FIXTURE_FRAGMENTS_CARTE,
  FIXTURE_GRAINE,
  FIXTURE_REVELATION,
  FIXTURE_REVELATION_SANS_D9,
} from "../../fin/fixtures";
import { modeleRevelation } from "../../fin/revelation/modele";
import { Revelation } from "../../fin/revelation/Revelation";
import { creerHote } from "../../hote";
import { MomentUne } from "../../spectacle/Une";
import { modeleUne, unesDeLaPartie } from "../../spectacle/une";
import { BulleGuide } from "../BulleGuide";
import { ecrireMoisAnnee } from "../format";
import { textesProvisoires } from "../textes";

const textes = textesProvisoires();
const hote = creerHote();
const journal = (texte: string): void => {
  document.body.dataset["dernier"] = texte;
};

function VitrineRevelation({ sansD9 }: { readonly sansD9: boolean }) {
  const [fini, setFini] = useState(false);
  const modele = modeleRevelation(
    {
      revelation: sansD9 ? FIXTURE_REVELATION_SANS_D9 : FIXTURE_REVELATION,
      depuisLancement: FIXTURE_DEPUIS_LANCEMENT,
      calendrier: FIXTURE_CALENDRIER,
      graine: FIXTURE_GRAINE,
      commandes: 6,
      fin: { nature: "terme" },
      trait: "prudente",
    },
    textes,
  );
  if (fini) return <VitrineFin />;
  return (
    <Revelation
      modele={modele}
      textes={textes}
      surRejouerCeMonde={() => {
        journal("rejouer_ce_monde");
      }}
      surAutreMonde={() => {
        journal("autre_monde");
      }}
      surPasser={() => {
        setFini(true);
      }}
      surEtape={(n) => {
        journal(`revelation.${String(n)}`);
      }}
    />
  );
}

function VitrineFin() {
  const carte = modeleCarte({
    depuisLancement: FIXTURE_DEPUIS_LANCEMENT,
    faits: FIXTURE_FAITS,
    commandes: 6,
    graine: FIXTURE_GRAINE,
    code: "B28-7-7F3A-21C9",
    domaine: "exemple.invalid",
    studio: null,
    calendrier: FIXTURE_CALENDRIER,
    indiceDernierMois: 11,
    moisDefaite: null,
    fragments: FIXTURE_FRAGMENTS_CARTE,
  });
  return (
    <EcranFin
      issue={{ nature: "mois_12", debut: ecrireMoisAnnee(0, FIXTURE_CALENDRIER), fin: ecrireMoisAnnee(11, FIXTURE_CALENDRIER) }}
      graine={FIXTURE_GRAINE}
      code="B28-7-7F3A-21C9"
      carte={carte}
      lien={{ avecBilan: "https://exemple.invalid/v/7/#/defi/B28-7-7F3A-21C9/1ABC", codeSeul: "https://exemple.invalid/v/7/#/defi/B28-7-7F3A-21C9" }}
      partage={hote.partage}
      configuration={{ ...configurationFin(), adresseSteam: "https://exemple.invalid/steam" }}
      surRejouerCeMonde={() => {
        journal("rejouer_ce_monde");
      }}
      surAutreMonde={() => {
        journal("autre_monde");
      }}
      surExporter={() => {
        journal("exporter");
      }}
      surRelireBilan={null}
    />
  );
}

function VitrineUne() {
  const [ouverte, setOuverte] = useState(true);
  const une = unesDeLaPartie(FIXTURE_FAITS)[2];
  const modele =
    une === undefined
      ? null
      : modeleUne(une, {
          faits: FIXTURE_FAITS,
          graine: FIXTURE_GRAINE,
          commandes: 6,
          calendrier: FIXTURE_CALENDRIER,
          textes,
          fragmentsCarte: FIXTURE_FRAGMENTS_CARTE,
        });
  return (
    <main>
      <button
        type="button"
        data-testid="ouvrir-une"
        onClick={() => {
          setOuverte(true);
        }}
      >
        {textes.entite("journal_soir")}
      </button>
      {ouverte && modele !== null && (
        <MomentUne
          modele={modele}
          surFermer={() => {
            setOuverte(false);
          }}
        />
      )}
    </main>
  );
}

function VitrineBulle() {
  const [ouverte, setOuverte] = useState(true);
  return (
    <main style={{ padding: "16px" }}>
      <button type="button" id="cible-bulle">
        {textes.entite("journal_echo")}
      </button>
      {ouverte && (
        <BulleGuide
          id="tableau"
          cible="cible-bulle"
          question={textes.fragment("textes.rejeu.aide.meme")}
          surCompris={() => {
            setOuverte(false);
            journal("compris");
          }}
          surPlusTard={() => {
            setOuverte(false);
            journal("plus_tard");
          }}
        />
      )}
    </main>
  );
}

function Vitrine() {
  switch (location.hash) {
    case "#revelation-sans-d9":
      return <VitrineRevelation sansD9 />;
    case "#fin":
      return <VitrineFin />;
    case "#une":
      return <VitrineUne />;
    case "#bulle":
      return <VitrineBulle />;
    default:
      return <VitrineRevelation sansD9={false} />;
  }
}

const racine = document.getElementById("vitrine");
if (racine) render(<Vitrine />, racine);
