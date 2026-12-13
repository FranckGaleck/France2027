"""Sources de données, une par fournisseur (docs/spec/53-pipeline.md). Ordre fixe : celles dont
l'intermédiaire est lu par une autre (attribut `after`) passent avant elle."""

from .dgfip_ircom import DgfipIrcom
from .ign_admin_express import IgnAdminExpress
from .insee_filosofi import InseeFilosofi
from .natural_earth import NaturalEarth

SOURCES = [IgnAdminExpress(), NaturalEarth(), InseeFilosofi(), DgfipIrcom()]
BY_ID = {s.id: s for s in SOURCES}
