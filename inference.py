import math
import pandas as pd
import shap

CAPTEURS = [
    "Air temperature [K]",
    "Process temperature [K]",
    "Rotational speed [rpm]",
    "Torque [Nm]",
    "Tool wear [min]",
]
FEATURES = ["Type", *CAPTEURS, "DeltaT", "Puissance", "Fatigue"]
TYPES = {"L": 0, "M": 1, "H": 2}
EQUIPES = {
    "Normal": "Surveillance habituelle",
    "HDF": "Électricien / thermique",
    "PWF": "Électricien",
    "OSF": "Mécanicien et conduite",
    "TWF": "Mécanicien",
    "RNF": "Inspection générale",
}


def preparer_mesures(df):
    """Même calcul pour le notebook et pour un relevé individuel."""
    x = df[["Type", *CAPTEURS]].copy()
    if not x["Type"].isin(TYPES).all():
        raise ValueError("Type inconnu")
    x["Type"] = x["Type"].map(TYPES)
    x["DeltaT"] = x["Process temperature [K]"] - x["Air temperature [K]"]
    x["Puissance"] = x["Torque [Nm]"] * 2 * math.pi * x["Rotational speed [rpm]"] / 60
    x["Fatigue"] = x["Torque [Nm]"] * x["Tool wear [min]"]
    return x[FEATURES]


def creer_variables(type_pompe, air, process, rpm, couple, usure):
    air, process, rpm, couple, usure = map(float, (air, process, rpm, couple, usure))
    if (
        not all(map(math.isfinite, (air, process, rpm, couple, usure)))
        or min(air, process, rpm) <= 0
        or min(couple, usure) < 0
    ):
        raise ValueError("Mesures non valides")
    row = [type_pompe, air, process, rpm, couple, usure]
    return preparer_mesures(pd.DataFrame([row], columns=["Type", *CAPTEURS]))


def diagnostic(bundle, x):
    if list(x.columns) != bundle["features"] or len(x) != 1:
        raise ValueError("Schéma incompatible")
    hors_plage = [
        c for c, (lo, hi) in bundle["ranges"].items() if not lo <= x.iloc[0][c] <= hi
    ]
    if hors_plage:
        return None, {}, hors_plage
    modele = bundle["model"]
    classe = str(modele.predict(x)[0])
    scores = dict(zip(modele.classes_, map(float, modele.predict_proba(x)[0])))
    return classe, scores, []


def expliquer(modele, x, classe):
    """Décomposer le score de la classe prédite pour un seul relevé."""
    indice = list(modele.classes_).index(classe)
    valeurs = shap.TreeExplainer(modele)(x)
    base = float(valeurs.base_values[0, indice])
    contributions = pd.Series(valeurs.values[0, :, indice], index=x.columns)
    return base, contributions.sort_values(key=abs, ascending=False)
