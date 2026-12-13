//! Attribut de traçabilité des mécanismes (ADR 0003, D1).
//!
//! S'écrit littéralement `#[mecanisme("…")]` après `use f27_macros::mecanisme;`, avec l'identifiant
//! d'une fiche validée de `docs/mecanismes/`. `tools/check_tracabilite.py` cherche ce motif dans le texte :
//! un chemin qualifié lui échapperait.
//!
//! L'attribut vérifie à la compilation la forme `^[A-Z]+-\d{3}$`, ajoute à l'item une ligne de
//! documentation renvoyant à `docs/mecanismes/<ID>.md` et le rend inchangé.
//!
//! ```compile_fail
//! #[f27_macros::mecanisme("fis-001")]
//! fn f() {}
//! ```
//!
//! ```compile_fail
//! #[f27_macros::mecanisme(FIS_001)]
//! fn f() {}
//! ```

use proc_macro::{Delimiter, Group, Ident, Literal, Punct, Spacing, Span, TokenStream, TokenTree};

/// Rattache un item à sa fiche de mécanisme ; identité sur l'item.
#[proc_macro_attribute]
pub fn mecanisme(argument: TokenStream, item: TokenStream) -> TokenStream {
    match lire_identifiant(argument) {
        Ok(id) => {
            let doc = format!(" Mécanisme {id} : voir la fiche `docs/mecanismes/{id}.md`.");
            let mut sortie = attribut_doc(&doc);
            sortie.extend(item);
            sortie
        }
        Err((message, span)) => {
            let mut sortie = erreur_compilation(&message, span);
            sortie.extend(item);
            sortie
        }
    }
}

fn lire_identifiant(argument: TokenStream) -> Result<String, (String, Span)> {
    let jetons: Vec<TokenTree> = argument.into_iter().collect();
    let attendu = "attendu : #[mecanisme(\"ABC-123\")], un littéral de chaîne";
    let [TokenTree::Literal(lit)] = jetons.as_slice() else {
        let span = jetons.first().map_or_else(Span::call_site, TokenTree::span);
        return Err((attendu.to_owned(), span));
    };
    let brut = lit.to_string();
    let Some(id) = brut.strip_prefix('"').and_then(|s| s.strip_suffix('"')) else {
        return Err((attendu.to_owned(), lit.span()));
    };
    if !forme_valide(id) {
        return Err((
            format!("identifiant de mécanisme « {id} » invalide : forme attendue ^[A-Z]+-\\d{{3}}$"),
            lit.span(),
        ));
    }
    Ok(id.to_owned())
}

/// `^[A-Z]+-\d{3}$`.
fn forme_valide(id: &str) -> bool {
    let Some((prefixe, numero)) = id.split_once('-') else {
        return false;
    };
    !prefixe.is_empty()
        && prefixe.bytes().all(|b| b.is_ascii_uppercase())
        && numero.len() == 3
        && numero.bytes().all(|b| b.is_ascii_digit())
}

fn attribut_doc(texte: &str) -> TokenStream {
    let interieur: TokenStream = [
        TokenTree::Ident(Ident::new("doc", Span::call_site())),
        TokenTree::Punct(Punct::new('=', Spacing::Alone)),
        TokenTree::Literal(Literal::string(texte)),
    ]
    .into_iter()
    .collect();
    [
        TokenTree::Punct(Punct::new('#', Spacing::Alone)),
        TokenTree::Group(Group::new(Delimiter::Bracket, interieur)),
    ]
    .into_iter()
    .collect()
}

fn erreur_compilation(message: &str, span: Span) -> TokenStream {
    let mut lit = Literal::string(message);
    lit.set_span(span);
    let mut args = Group::new(Delimiter::Parenthesis, TokenTree::Literal(lit).into());
    args.set_span(span);
    let mut point_virgule = Punct::new(';', Spacing::Alone);
    point_virgule.set_span(span);
    let mut bang = Punct::new('!', Spacing::Alone);
    bang.set_span(span);
    [
        TokenTree::Ident(Ident::new("compile_error", span)),
        TokenTree::Punct(bang),
        TokenTree::Group(args),
        TokenTree::Punct(point_virgule),
    ]
    .into_iter()
    .collect()
}
