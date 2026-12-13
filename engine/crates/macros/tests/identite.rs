//! L'attribut rend l'item inchangé. Le chemin qualifié est voulu ici : l'identifiant de test `TST-001`
//! n'a pas de fiche et ne doit pas être vu par `tools/check_tracabilite.py`.

#[f27_macros::mecanisme("TST-001")]
fn double(x: u32) -> u32 {
    2 * x
}

#[f27_macros::mecanisme("ABCDE-999")]
#[derive(Debug, PartialEq)]
struct Bareme {
    seuil: u32,
}

#[test]
fn item_inchange() {
    assert_eq!(double(21), 42);
    assert_eq!(Bareme { seuil: 3 }, Bareme { seuil: 3 });
}
