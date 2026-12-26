# Peut-on diagnostiquer une panne à partir d’un seul relevé ?

*Projet de fin d’année · 5ᵉ année · Étude en binôme*

## Du problème industriel à l’expérience

Dans le contexte d’une laverie, une perte de refroidissement et une surcharge mécanique appellent des vérifications différentes. Nous cherchons à orienter ce premier diagnostic à partir d’un seul relevé. Le jeu [AI4I 2020](https://doi.org/10.24432/C5HS5C) décrit une machine simulée. Le lien avec les motopompes repose sur une analogie pédagogique entre les mécanismes physiques.

Nous avons écarté 24 observations présentant plusieurs causes et 9 pannes sans cause identifiée. Ce choix rend possible une classification à étiquette unique. Il exclut aussi les pannes simultanées du périmètre de l’étude. Pour 18 observations dont la cause détaillée contredit l’indicateur global, nous retenons la cause détaillée. Les identifiants et toutes les colonnes de panne restent exclus des entrées.

Le modèle reçoit cinq mesures, la gamme de machine et trois indicateurs calculés. La puissance combine couple et vitesse. Elle permet de distinguer deux machines tournant à vitesse égale sous des charges différentes. Le produit du couple et de l’usure sert à représenter la sollicitation cumulée. L’écart de température complète la lecture de la vitesse pour caractériser le refroidissement.

## De la simulation à une laverie de Khouribga

Nous proposons une instrumentation pour étudier une motopompe à pulpe dans le contexte du groupe OCP. Aucun plan d’instrumentation du site ne nous a été fourni. Les capteurs ci-dessous sont des pistes à valider sur place. Les [deux schémas de principe](Schemas_laverie.pdf) illustrent le procédé et les points de mesure.

| Entrée AI4I | Grandeur proposée sur la motopompe | Unité | Capteur ou source possible |
| --- | --- | --- | --- |
| Type | Famille du groupe moteur-pompe | Catégorie | Plaque et fiche équipement. Définir les familles avec le site avant tout codage L, M ou H. |
| Air temperature | Température ambiante à l’entrée de ventilation du moteur | K | Sonde Pt100 d’ambiance. Ajouter 273,15 à une mesure en °C. |
| Process temperature | Température du bobinage moteur, par analogie thermique | K | Sonde Pt100 intégrée au bobinage. Documenter son emplacement et convertir les °C en K. |
| Rotational speed | Vitesse de rotation de l’arbre | tr/min | Codeur rotatif ou tachymètre. Préciser quel arbre est mesuré. |
| Torque | Couple transmis sur le même arbre | N·m | Couplemètre ou estimation du variateur à confronter à une mesure de référence. |
| Tool wear | Temps de marche de la roue depuis son remplacement | min | Compteur de marche de l’automate et historique des interventions. Comparer ce temps aux inspections de la roue. |

Le temps de marche ne mesure pas la perte de matière. Deux roues du même âge peuvent subir des abrasions différentes selon la pulpe. De même, un bobinage chaud et l’air ambiant ne reproduisent pas le procédé simulé par AI4I. Il faudrait réestimer les seuils thermiques et réentraîner le modèle avant toute utilisation sur site. Pour le diagnostic hydraulique, nous proposerions aussi de relever le débit et les pressions d’aspiration et de refoulement.

Les trois indicateurs se calculent à partir de mesures synchronisées. ΔT est la différence de température en K. La puissance mécanique en W vaut le couple multiplié par 2π et par la vitesse en tr/min, puis divisé par 60. Le produit couple × temps en N·m·min est un indicateur empirique, sans valeur de mesure directe de fatigue.

**Références techniques.** La [documentation de surveillance des pompes à pulpe de Metso](https://www.metso.com/mining/slurry-handling/pumps-condition-monitoring-service/) décrit le choix des paramètres selon la machine et ses défauts probables. La [fiche UCI](https://doi.org/10.24432/C5HS5C) décrit les variables synthétiques. La correspondance ci-dessus relève de notre proposition.

## Comment avons-nous choisi le modèle ?

Parmi les 9 967 observations retenues, 7 973 servent à l’apprentissage et 1 994 au bilan historique. Pour chaque candidat, les trois plis stratifiés sont identiques. Les transformations statistiques sont apprises à l’intérieur des plis. Nous privilégions le F1 macro car une réponse systématiquement normale donnerait une exactitude élevée sans identifier une seule panne.

**Périmètre des modèles.** Le support de lancement cite sept familles possibles en page 18 et demande deux références et cinq modèles en page 32. Nous comparons le vote majoritaire et un arbre de profondeur 5 à la régression logistique, aux k plus proches voisins, à Random Forest, à Extra Trees et à un SVC à noyau radial. Ce choix couvre des approches linéaire, locale, à noyau et par ensembles d’arbres dans une bibliothèque commune. XGBoost et LightGBM ajouteraient deux bibliothèques et un nouveau travail de réglage pour étudier le boosting. Nous ne les avons pas évalués et ne pouvons pas conclure sur leur gain éventuel.

**Déséquilibre des classes.** Nous avons comparé la pondération automatique des classes (`class_weight="balanced"`) à l’absence de pondération pour la régression logistique, les deux ensembles d’arbres et le SVC. Chaque ajustement calcule ses poids avec les seules étiquettes de son pli d’apprentissage. KNN utilise une pondération des voisins, distincte de la pondération des classes. L’arbre de référence retenu reste sans pondération.

Nous avons privilégié cette option proposée aux pages 18 et 29 du support. Un SMOTE standard pourrait interpoler des codes de gamme fractionnaires et rendre les produits calculés incohérents avec les capteurs. Un essai futur pourrait rééchantillonner les mesures brutes avec une méthode adaptée aux catégories, puis recalculer les indicateurs dans chaque pli. La séparation des plis protège la validation. Aucune méthode ne peut créer un signal physique absent des capteurs.

[Comparaison des sept candidats](resultats/comparaison_cv.csv) · [Détail des neuf plis supplémentaires](resultats/stabilite.csv)

L’arbre de profondeur 5 atteint un F1 macro de 0,6461 contre 0,6446 pour la forêt. Les neuf plis supplémentaires donnent des moyennes de 0,6468 et 0,6463. L’arbre devance la forêt sur cinq plis sur neuf. Nous le retenons car il arrive en tête du premier classement et permet de suivre chaque décision. L’écart observé ne démontre pas une supériorité générale.

## Ce que signifie une prédiction normale

La [matrice de confusion](resultats/matrice_confusion.csv) permet de distinguer deux erreurs importantes pour un technicien. Une fausse alerte mobilise une équipe inutilement. Une panne classée normale peut retarder une inspection. Une troisième erreur consiste à détecter une panne tout en orientant l’intervention vers la mauvaise cause.

Sur le test historique, l’exactitude atteint **99,20 %** et le F1 macro **0,6515**. Sur 65 pannes, 53 sont correctement identifiées. Les 8 cas d’usure (TWF) et les 4 pannes aléatoires (RNF) sont tous classés normaux.

| Cause réelle | Cas reconnus | Interprétation |
| --- | ---: | --- |
| Refroidissement (HDF) | 21 sur 21 | Quatre relevés normaux sont aussi classés HDF. Parmi les 25 alertes, 84 % sont correctes. |
| Puissance (PWF) | 16 sur 16 | Les seuils de puissance sont faciles à retrouver dans la simulation. |
| Surcharge (OSF) | 16 sur 16 | La gamme et le produit couple × usure apportent une information discriminante. |
| Usure (TWF) | 0 sur 8 | L’usure seule ne détermine pas l’instant de rupture. |
| Panne aléatoire (RNF) | 0 sur 4 | La simulation ne fournit pas de signature exploitable. |

Ces résultats décrivent le classifieur sur le lot entier. L’application ajoute un contrôle des plages de saisie. Un refus de diagnostic ne doit jamais être compté comme une prédiction normale.

## Ce que nous pouvons vérifier avec SHAP

L’[analyse des contributions](resultats/shap_importance.png) décompose le score d’une classe en contributions des variables. Nous vérifions pour chaque observation d’apprentissage que la somme des contributions et de la valeur de base retrouve le score du modèle. L’[exemple de refroidissement](resultats/shap_exemple_hdf.png) permet de suivre cette décomposition sur un seul cas. Les mesures et leurs produits sont liés entre eux. Il faut donc éviter de déduire qu’une variable explique à elle seule un mécanisme physique.

Dans l’exemple HDF, l’écart de 8,5 K contribue pour environ +0,47 et la vitesse de 1 331 tr/min pour +0,41 au score de refroidissement. Ce score passe de 0,011 en moyenne à 0,903 pour ce relevé. Il ne s’agit pas d’une probabilité calibrée de panne réelle.

## Comment réaliser une validation indépendante ?

Le lot historique avait déjà servi à comparer des modèles dans une première version du travail. Réexécuter le protocole ou changer la graine aléatoire ne rendrait pas ces données inédites. Nous proposons les étapes suivantes avant toute extrapolation à une laverie.

1. **Définir les mesures.** Avec l’équipe métier, définir l’équivalent de chaque capteur, les unités, les classes et la façon de mesurer l’usure. Si l’équivalence n’est pas établie, revoir le modèle avant l’essai.
2. **Figer l’expérience.** Conserver une copie du modèle, du code de calcul et des bornes. Définir avant l’évaluation les critères acceptables de panne manquée et de fausse alerte.
3. **Constituer un lot inédit.** Conserver les dates et identifiants de machines pour contrôler les recouvrements. Établir la référence à partir de diagnostics de maintenance confirmés sans accès aux prédictions. Consigner les cas ambigus.
4. **Évaluer une seule fois.** Compter les relevés refusés et préciser le taux de couverture. Sur les relevés acceptés, présenter les effectifs, les rappels par cause, le F1 macro et les erreurs d’orientation. Une classe absente reste non évaluée.
5. **Préserver la traçabilité.** Si ce bilan conduit à modifier le modèle, prévoir un autre lot inédit pour le valider.

## Démonstration à deux voix

Le premier membre peut expliquer le choix des entrées et le piège de l’exactitude, puis montrer les deux meilleurs scores de validation. Le second peut reproduire un défaut thermique, modifier une seule mesure et rapprocher la réponse de l’arbre de l’explication SHAP. Le binôme peut conclure sur les pannes que les capteurs ne permettent pas de distinguer et proposer les données à recueillir.
