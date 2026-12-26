"""Démonstration du PFA de diagnostic des motopompes."""

from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

from inference import CAPTEURS, EQUIPES, creer_variables, diagnostic, expliquer

st.set_page_config(page_title="Diagnostic des motopompes", page_icon="⚙️", layout="wide")

EXEMPLES = {
    "Régime normal": ("M", 298.1, 308.6, 1551, 42.8, 0),
    "Refroidissement": ("L", 300.0, 308.4, 1300, 40.0, 100),
    "Puissance faible": ("M", 300.0, 310.0, 1600, 18.0, 80),
    "Surcharge": ("L", 300.0, 310.0, 1400, 56.0, 220),
}
LIBELLES = ["Air (K)", "Procédé (K)", "Vitesse (tr/min)", "Couple (N·m)", "Usure (min)"]
CAUSES = {
    "Normal": "Aucune anomalie reconnue",
    "HDF": "Défaut de refroidissement",
    "PWF": "Puissance hors limites",
    "OSF": "Surcharge mécanique",
    "TWF": "Usure de l’outil",
    "RNF": "Panne aléatoire",
}


@st.cache_resource
def charger(chemin, date_modification):
    # L’horodatage invalide le cache après un nouvel export du notebook.
    return joblib.load(chemin)


def afficher_explication(modele, x, classe, score):
    libelles = dict(zip(CAPTEURS, LIBELLES))
    libelles.update(
        Type="Gamme",
        DeltaT="Écart thermique (K)",
        Puissance="Puissance (W)",
        Fatigue="Sollicitation (N·m·min)",
    )
    base, contributions = expliquer(modele, x, classe)
    st.markdown("#### Pourquoi ce diagnostic ?")
    st.caption(
        f"SHAP · Score de {classe} dans l’arbre, de {base:.4f} en moyenne à {score:.4f} pour ce relevé."
    )
    principaux = contributions[contributions.abs() > 1e-9].head(3)
    for variable, effet in principaux.items():
        valeur = x.at[0, variable]
        mesure = "LMH"[int(valeur)] if variable == "Type" else f"{valeur:.2f}"
        st.markdown(f"**{libelles[variable]}** · {mesure} → **{effet:+.4f}**")
    reste = contributions.sum() - principaux.sum()
    st.caption(
        f"Autres contributions cumulées {reste:+.4f}. Un signe + augmente le score de cette classe, "
        "un signe − le diminue. Ces effets expliquent le modèle et ne prouvent pas la cause physique."
    )


def afficher_resultat(x, bundle):
    classe, scores, erreurs = diagnostic(bundle, x)
    if erreurs:
        st.error("Relevé hors des plages d’apprentissage. Diagnostic suspendu.")
        for col in erreurs:
            lo, hi = bundle["ranges"][col]
            st.write(
                f"{LIBELLES[CAPTEURS.index(col)]} · {x.at[0, col]:g} saisi, plage de {lo:g} à {hi:g}."
            )
        return

    a, b, c = st.columns(3)
    a.metric("Écart thermique", f"{x.at[0, 'DeltaT']:.1f} K")
    b.metric("Puissance", f"{x.at[0, 'Puissance']:.0f} W")
    c.metric("Sollicitation", f"{x.at[0, 'Fatigue']:.0f} N·m·min")
    st.divider()
    st.subheader(f"{classe} · {CAUSES[classe]}")
    st.write("**Orientation indicative** · " + EQUIPES[classe])
    if classe == "Normal":
        st.info(
            "Un résultat normal ne permet pas d’exclure une panne liée à l’usure ou une panne aléatoire."
        )
    else:
        st.warning("Ce résultat doit être confirmé par une inspection humaine.")
    afficher_explication(bundle["model"], x, classe, scores[classe])
    with st.expander("Examiner les scores des six classes"):
        st.caption(
            "Ces scores ne sont pas calibrés. Un score de 1 ne garantit pas le diagnostic."
        )
        tableau = pd.DataFrame(
            [
                {"Classe": k, "Diagnostic": CAUSES[k], "Score": v}
                for k, v in scores.items()
            ]
        ).sort_values("Score", ascending=False)
        st.dataframe(
            tableau,
            hide_index=True,
            column_config={
                "Score": st.column_config.ProgressColumn(
                    "Score", min_value=0.0, max_value=1.0, format="%.3f"
                )
            },
        )


chemin = Path(__file__).with_name("modele_motopompes.joblib")
try:
    bundle = charger(chemin, chemin.stat().st_mtime_ns)
except Exception as exc:
    st.error(
        f"Impossible de charger le modèle du projet. Vérifier le fichier et les dépendances. {exc}"
    )
    st.stop()

st.caption("PFA   /   5ᵉ année   /   Maintenance industrielle")
st.title("Diagnostic des motopompes")
st.write("Étude sur données synthétiques AI4I 2020 · " + bundle["model_name"])
st.info(
    "Ce prototype classe un relevé instantané. Il ne prédit pas la date d’une panne. "
    "La détection de l’usure (TWF) et des pannes aléatoires (RNF) reste peu fiable."
)

cas = st.radio("Exemple de départ modifiable", list(EXEMPLES), horizontal=True)
type_initial, *valeurs = EXEMPLES[cas]
gauche, droite = st.columns([1, 1.15], gap="large")
with gauche, st.container(border=True):
    st.subheader("1 · Relevé des capteurs")
    types = ["L", "M", "H"]
    gamme = st.selectbox(
        "Gamme de la machine", types, index=types.index(type_initial), key=cas
    )
    champs = st.columns(2)
    mesures = []
    for i, (label, valeur) in enumerate(zip(LIBELLES, valeurs)):
        lo, hi = bundle["ranges"][CAPTEURS[i]]
        mesures.append(
            champs[i % 2].number_input(
                label,
                value=float(valeur),
                step=1.0 if i in (2, 4) else 0.1,
                key=f"{cas}_{i}",
                help=f"Plage observée de {lo:g} à {hi:g}",
            )
        )
    st.caption("Le diagnostic est recalculé après chaque modification validée.")
with droite, st.container(border=True):
    st.subheader("2 · Diagnostic indicatif")
    try:
        afficher_resultat(creer_variables(gamme, *mesures), bundle)
    except ValueError:
        st.error(
            "Vérifier les mesures. Températures et vitesse doivent être positives, couple et usure non négatifs."
        )

with st.expander("Comment lire les indicateurs physiques ?"):
    st.markdown(
        """
- **Écart thermique** = température du procédé − température de l’air. Un faible écart combiné à une faible vitesse caractérise HDF dans le jeu étudié.
- **Puissance mécanique** = couple × 2π × vitesse / 60. Les valeurs extrêmes caractérisent PWF.
- **Sollicitation** = couple × usure. Les seuils de surcharge OSF dépendent de la gamme.

Les règles proviennent de la simulation AI4I. Leur transposition aux pompes de laverie reste à valider.
"""
    )
