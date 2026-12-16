//! Algèbre linéaire déterministe (ADR 0003-A4a, point 7) : matrices symétriques rangées en **triangle
//! inférieur par lignes** (`P(P+1)/2` réels, indice `i(i+1)/2 + j` pour `j ≤ i`), Cholesky et produits
//! matrice-vecteur dans l'ordre des indices. Sommes internes séquentielles de gauche à droite à partir de 0
//! (`somme_ordonnee`, D7) ; aucun parallélisme.

use crate::erreur::ErreurMoteur;
use crate::somme::somme_ordonnee;

/// Taille du triangle inférieur d'une matrice `n × n`.
pub const fn taille_triangle(n: usize) -> usize {
    n * (n + 1) / 2
}

/// Indice de l'élément `(i, j)`, `j ≤ i`, dans le triangle inférieur rangé par lignes.
#[inline]
pub const fn indice(i: usize, j: usize) -> usize {
    i * (i + 1) / 2 + j
}

/// Matrice identité `n × n` en triangle inférieur.
pub fn identite(n: usize) -> Vec<f64> {
    let mut t = vec![0.0; taille_triangle(n)];
    for i in 0..n {
        t[indice(i, i)] = 1.0;
    }
    t
}

/// Facteur de Cholesky `L` (triangle inférieur rangé par lignes) de la matrice symétrique `a` (son triangle
/// inférieur), avec `L Lᵀ = a`. Boucles dans l'ordre des lignes. Un pivot `≤ 0` ou non fini donne
/// `CalculNumerique` : c'est un bogue de modèle, sans repli silencieux (A4a, point 6).
pub fn cholesky(a: &[f64], n: usize) -> Result<Vec<f64>, ErreurMoteur> {
    if a.len() != taille_triangle(n) {
        return Err(ErreurMoteur::calcul(format!(
            "cholesky : {} réels pour une matrice {n} × {n}",
            a.len()
        )));
    }
    let mut l = vec![0.0; a.len()];
    for i in 0..n {
        for j in 0..=i {
            let s = somme_ordonnee((0..j).map(|k| l[indice(i, k)] * l[indice(j, k)]));
            let v = a[indice(i, j)] - s;
            if i == j {
                if !(v > 0.0 && v.is_finite()) {
                    return Err(ErreurMoteur::calcul(format!(
                        "cholesky : pivot {v} non positif à la ligne {i}"
                    )));
                }
                l[indice(i, i)] = v.sqrt();
            } else {
                l[indice(i, j)] = v / l[indice(j, j)];
            }
        }
    }
    Ok(l)
}

/// `y = L x` pour `L` triangulaire inférieure rangée par lignes : `y_i = Σ_{k ≤ i} L_ik x_k`, dans l'ordre
/// des indices.
pub fn produit_triangle_vecteur(l: &[f64], x: &[f64]) -> Vec<f64> {
    let n = x.len();
    (0..n)
        .map(|i| somme_ordonnee((0..=i).map(|k| l[indice(i, k)] * x[k])))
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn cholesky_connu() {
        // A = [[4, 2], [2, 3]] : L = [[2, 0], [1, √2]].
        let l = cholesky(&[4.0, 2.0, 3.0], 2).unwrap();
        assert_eq!(l, vec![2.0, 1.0, 2f64.sqrt()]);
        assert_eq!(cholesky(&identite(3), 3).unwrap(), identite(3));
        let y = produit_triangle_vecteur(&l, &[1.0, 1.0]);
        assert_eq!(y, vec![2.0, 1.0 + 2f64.sqrt()]);
    }

    #[test]
    fn pivot_non_positif() {
        // [[1, 2], [2, 1]] n'est pas définie positive.
        let e = cholesky(&[1.0, 2.0, 1.0], 2).unwrap_err();
        assert_eq!(e.code(), "CALCUL_NUMERIQUE");
        assert_eq!(cholesky(&[1.0, 0.0], 2).unwrap_err().code(), "CALCUL_NUMERIQUE");
    }

    #[test]
    fn reconstruction() {
        // Matrice de corrélation à 4 dimensions : L Lᵀ redonne A à 1e-15 près.
        let a = [1.0, 0.5, 1.0, 0.25, 0.5, 1.0, 0.125, 0.25, 0.5, 1.0];
        let l = cholesky(&a, 4).unwrap();
        for i in 0..4 {
            for j in 0..=i {
                let s: f64 = (0..=j).map(|k| l[indice(i, k)] * l[indice(j, k)]).sum();
                assert!((s - a[indice(i, j)]).abs() < 1e-15);
            }
        }
    }
}
