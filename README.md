# Tripl'XL

Plateforme pour comparer trois croisements Angus sur vaches laitières (Jersiaise, Normande, Prim'Holstein) élevés à l'herbe : performances de croissance, composition de la carcasse, qualité sensorielle et qualité nutritionnelle.

**Ouvrir la plateforme : https://johnalbechaalany.github.io/TriplXL/**

La page tient en un seul fichier, `index.html`. Elle fonctionne sans serveur, y compris hors ligne.

## Données

94 bovins croisés (44 génisses, 50 bœufs) de l'essai Tripl'XL (INRAE). Les fichiers Excel d'origine ne sont pas dans ce dépôt.

- `out/data_clean_age.json` : données nettoyées utilisées par la plateforme.
- `out/removed.json` : animaux et valeurs retirés, avec la raison.
- `scripts/bounds.json` : bornes et sens favorable de chaque mesure, fixés par l'équipe.

## Méthode

- Chaque mesure est ramenée entre 0 et 1 selon ses bornes, dans le sens favorable.
- La note d'une dimension est la moyenne géométrique de ses mesures. Il n'y a pas de note si plus de la moitié des mesures manque.
- Les croisements sont comparés par régression linéaire en tenant compte du sexe et du lot d'abattage. Les tests sont corrigés pour le nombre de mesures testées (FDR, Benjamini-Hochberg).
- Le simulateur « Et si… » applique l'effet moyen du PV, du GMQ ou de l'âge sur chaque mesure, à croisement, sexe et lot égaux. Seuls les effets démontrés (FDR < 0,05) sont appliqués.

## Reconstruire la plateforme

Placer les deux fichiers d'origine dans `sources/` :

- `SynthesTriplScotch2021_23_TCDmub_pour_MODELE_FINAL.xlsx`
- `FICHIER_AG_VIT_du_7_7_26_Copie_de_BdD_TriplScotch2021_23-V2.xlsx`

Puis, depuis la racine du dépôt :

```
python scripts/build.py      # lecture des fichiers Excel
python scripts/clean.py      # retrait des valeurs aberrantes
python scripts/lot.py        # lot d'abattage et âge à l'abattage
python scripts/score.py      # notes de 0 à 1
python scripts/models.py     # moyennes ajustées par croisement
python scripts/sig.py        # tests et effets du simulateur
python scripts/sig_pairs.py  # tests par paire de croisements
python scripts/assemble.py   # écrit index.html
python scripts/check.py      # vérifie les calculs de la page contre Python
```

Dépendances : Python 3, openpyxl, numpy, scipy, pandas, statsmodels. `check.py` demande aussi Playwright.

Réalisation : John Albechaalany, Bordeaux Sciences Agro.
