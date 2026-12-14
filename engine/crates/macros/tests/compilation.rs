//! Tests de non-compilation de `#[mecanisme("…")]` : chaque cas de `tests/ui/` doit être refusé avec le
//! message attendu (fichier `.stderr` voisin), ce qui distingue un refus de forme d'une autre erreur.

#[test]
fn formes_refusees() {
    trybuild::TestCases::new().compile_fail("tests/ui/*.rs");
}
