# Diagnostic des motopompes en laverie

**PFA de 5ᵉ année · Projet en binôme**

Le prototype classe un relevé de capteurs en six catégories. Les données sont synthétiques. Aucune décision de maintenance réelle ne doit reposer sur cette démonstration.

## Lecture du dossier jury

Extraire `PFA_Motopompes_5A_Jury.zip` avant toute exécution. Commencer par le [rapport](Rapport_PFA.pdf) ou sa [version Markdown](Synthese.md), puis consulter les [schémas de la laverie et des capteurs](Schemas_laverie.pdf). Le notebook contient les sorties enregistrées et un sommaire S3, S6 et S7–S8. Le dossier comprend aussi le CSV, le modèle entraîné, les figures, les tableaux de résultats, les tests et les scripts de lancement. Le code et les résultats correspondent au même commit Git. Les archives locales, les caches et l’environnement virtuel sont exclus.

Les schémas créés pour ce projet remplacent les illustrations sans attribution vérifiable des pages 3 et 6 du support de lancement. Le support de cours complet reste en dehors de cette distribution.

## Lancer la démonstration

Sur le poste déjà configuré, ouvrir **lancer_app.bat**. Sur une autre machine, extraire tout le dossier et ouvrir un terminal à sa racine. Nous utilisons Python 3.12 en 64 bits. La première installation nécessite Internet. Le CSV et le modèle sont inclus pour travailler ensuite hors ligne.

### Windows, PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\lancer_app.bat
```

Si Python 3.12 est déjà actif dans Conda, remplacer la première commande par `python -m venv .venv`. À chaque changement de poste, recréer l’environnement local.

### Linux ou macOS

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Choisir un exemple, puis faire varier les mesures. Pour illustrer le refroidissement, partir de l’exemple « Refroidissement » et passer la température du procédé de 308,4 à 310 K. Observer l’effet sur ΔT, la classe et les contributions dans « Pourquoi ce diagnostic ? ». TreeExplainer calcule les effets signés sur le score de la classe affichée. Le premier démarrage peut être plus long pendant le chargement de SHAP. Une température d’air de 450 K illustre le refus d’un relevé hors plage. Arrêter le serveur avec Ctrl+C.

## Reproduire l’étude

Sous Windows, depuis la racine du projet et avec le même environnement, exécuter les commandes suivantes. Sous Linux ou macOS, remplacer `.\.venv\Scripts\python.exe` par `python` après activation.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-notebook.txt
.\.venv\Scripts\python.exe -m jupyterlab
```

Ouvrir le fichier `.ipynb` dans JupyterLab, choisir le noyau de cet environnement et exécuter toutes les cellules dans l’ordre. Le notebook lit le CSV local, écrit dans `resultats/` et remplace le modèle à la dernière étape. Relancer l’application après export. Charger uniquement un modèle Joblib de confiance.

Pour contrôler les calculs, la somme des contributions SHAP, la validité des entrées, le schéma des variables et les quatre exemples Streamlit, lancer depuis la racine du projet la commande suivante.

```powershell
.\.venv\Scripts\python.exe -m unittest -v test_projet
```

## Repères dans le dossier

| Fichier | Rôle |
| --- | --- |
| `donnees/ai4i2020.csv` | 10 000 observations brutes, 14 colonnes |
| `PFA_Motopompes_Exploration_Modelisation_Validation.ipynb` | Exploration, comparaison, bilan historique, SHAP et export |
| `inference.py` | Transformation commune à l’entraînement et à la saisie |
| `modele_motopompes.joblib` | Modèle, schéma, versions et bornes observées |
| `app.py` | Interface de démonstration |
| `resultats/` | Tableaux et figures reproduits par le notebook |
| `Synthese.md` | Discussion des résultats et proposition de validation indépendante |

## Données et périmètre

S. Matzka (2020), [AI4I 2020 Predictive Maintenance Dataset](https://doi.org/10.24432/C5HS5C), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Le CSV brut est conservé. Le filtrage et les calculs sont documentés dans le notebook. L’usure d’outil sert d’analogie pour l’étude pédagogique. Elle ne constitue pas une mesure validée de l’usure d’une pompe OCP.

Le test historique a servi dans une version antérieure. Les résultats sont descriptifs et ne constituent pas une validation externe.
