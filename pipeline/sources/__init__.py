"""Sources de données, une par fournisseur (docs/spec/53-pipeline.md). Ordre fixe : celles dont
l'intermédiaire est lu par une autre (attribut `after`) passent avant elle.

`SOURCES` : sources du jeu, citées par l'Almanach (data/jeu/sources.json). `SOURCES_VALIDATION` : sources lues
seulement par les constructeurs de validation/donnees/ (ou archivées pour un épisode à venir) ; elles ne vont
pas au jeu et l'Almanach ne les cite pas. `BY_ID` réunit les deux (commandes fetch, process, <source>)."""

from .bce_irs import BceIrs
from .cor import Cor
from .dgfip_dvf import DgfipDvf
from .dgfip_ir_2042 import DgfipIr2042
from .dgfip_ir_stats import DgfipIrStats
from .dgfip_ircom import DgfipIrcom
from .dgfip_ircom_2020 import DgfipIrcom2020
from .dgfip_is import DgfipIs
from .dgfip_stat_ir import DgfipStatIr
from .eurostat import Eurostat
from .ign_admin_express import IgnAdminExpress
from .insee_bdm import InseeBdm
from .insee_comptes import InseeComptes
from .insee_filosofi import InseeFilosofi
from .natural_earth import NaturalEarth

SOURCES = [
    IgnAdminExpress(),
    NaturalEarth(),
    InseeFilosofi(),
    DgfipIrcom(),
    DgfipIrStats(),
    DgfipIr2042(),
    InseeBdm(),
    InseeComptes(),
    BceIrs(),
    Eurostat(),
    Cor(),
    DgfipIs(),
]
SOURCES_VALIDATION = [DgfipIrcom2020(), DgfipStatIr(), DgfipDvf()]
BY_ID = {s.id: s for s in [*SOURCES, *SOURCES_VALIDATION]}
