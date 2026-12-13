//! Mécanismes économiques de France2027 (ADR 0003, D1).
//!
//! Fonctions pures sur les types de `f27_core`, sans entrée-sortie ni état global. Chaque mécanisme porte
//! l'attribut `#[mecanisme("…")]` (après `use f27_macros::mecanisme;`) et n'est codé qu'après validation de sa
//! fiche dans `docs/mecanismes/`.
//!
//! Vide au J0 avant FIS-001 (barème de l'impôt sur le revenu, tâche T12).

// Dépendances de D1, utilisées par FIS-001 (T12).
use f27_core as _;
use f27_macros as _;
