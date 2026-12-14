"""Sources de données, une par fournisseur (docs/spec/53-pipeline.md). Ordre fixe : celles dont
l'intermédiaire est lu par une autre (attribut `after`) passent avant elle."""

from .dgfip_ir_2042 import DgfipIr2042
from .dgfip_ir_stats import DgfipIrStats
from .dgfip_ircom import DgfipIrcom
from .ign_admin_express import IgnAdminExpress
from .insee_filosofi import InseeFilosofi
from .natural_earth import NaturalEarth

SOURCES = [IgnAdminExpress(), NaturalEarth(), InseeFilosofi(), DgfipIrcom(), DgfipIrStats(), DgfipIr2042()]
BY_ID = {s.id: s for s in SOURCES}
