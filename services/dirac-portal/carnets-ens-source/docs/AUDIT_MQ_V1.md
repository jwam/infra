# Audit de la série de mécanique quantique — version 1.0

Date : 13 juillet 2026

## Résumé exécutif

La source publiée contient exactement seize carnets, numérotés de 01 à 16, sans doublon ni numéro manquant. YAML, blocs Quarto, formules, tableaux, callouts, code et ressources passent le rendu complet.

L’audit initial a relevé une page d’accueil générique qui ne présentait pas la série achevée, l’absence de liens précédent/suivant, plusieurs titres abrégés dans la navigation globale, et le fait que les seize sources et leurs 74 ressources n’étaient pas encore suivies par Git. L’accueil et la navigation ont été reconstruits. Deux rendus complets de 69 pages ont réussi. Le contrôle final a vérifié 6 109 liens, ancres et ressources locaux sans erreur.

## Inventaire des carnets

« Accueil » aux extrémités ne désigne pas un carnet précédent ou suivant.

| No | Fichier | Titre et sous-titre | Position ; précédent / suivant | Ressources | Rendu |
|---:|---|---|---|---|---|
| 01 | 01-un-photon-deux-sorties.qmd | **Polarisation d’un photon** — Préparer, mesurer et prévoir | 1/16 ; Accueil / 02 | 3 SVG : montage-photon-pbs, sequence-selection, evolution-lame-phase | OK |
| 02 | 02-spin-un-demi.qmd | **Le spin 1/2** — Mesurer le spin dans plusieurs directions | 2/16 ; 01 / 03 | 3 SVG + 1 JPEG : stern-gerlach-setup, sg-three-sequences, bloch-sphere, stern-gerlach-silver-deposits-1922 | OK |
| 03 | 03-ammoniac-deux-etats.qmd | **L’ammoniac, système à deux états** — Du spectre aux oscillations | 3/16 ; 02 / 04 | 6 SVG : ammonia-inversion, ammonia-microwave-experiment, double-well-levels, ammonia-free-oscillation, ramsey-sequence, ammonia-maser | OK |
| 04 | 04-synthese-dimension-finie.qmd | **Mesures et évolution en dimension finie** — Observables, probabilités et dynamique unitaire | 4/16 ; 03 / 05 | 1 SVG : larmor-precession | OK |
| 05 | 05-produit-tensoriel-systemes-composes.qmd | **Produit tensoriel et systèmes composés** — Pourquoi les dimensions se multiplient-elles ? | 5/16 ; 04 / 06 | 5 SVG : two-photon-analyzers, tensor-grid, local-operators, interaction-phase, cnot-bell | OK |
| 06 | 06-intrication-etats-reduits.qmd | **Intrication et états réduits** — Quand l’état du tout ne se décompose pas en états des parties | 6/16 ; 05 / 07 | 5 SVG : density-matrix-coherence, selective-nonselective, two-sources-correlations, partial-trace-map, schmidt-decomposition | OK |
| 07 | 07-epr-bell.qmd | **EPR et inégalités de Bell** — Jusqu’où peut-on conserver une description locale classique ? | 7/16 ; 06 / 08 | 2 SVG : epr-chsh-setup, chsh-directions | OK |
| 08 | 08-non-clonage-teleportation.qmd | **Non-clonage et téléportation** — Ce que la linéarité interdit et ce que l’intrication permet | 8/16 ; 07 / 09 | 3 SVG : non-clonage-cnot, teleportation-protocole, mesure-bell-circuit | OK |
| 09 | 09-circuits-calcul-zx.qmd | **Circuits quantiques et calcul ZX** — Quand un diagramme devient un calcul exact | 9/16 ; 08 / 10 | 6 SVG : circuit-composition, circuit-bell, spider-z-copy, spider-x-copy, cnot-zx, teleportation-yanking | OK |
| 10 | 10-hilbert-dimension-infinie.qmd | **De \(\mathbb C^N\) à l’espace de Hilbert infini** — Que devient un état lorsque ses coordonnées sont indexées continûment ? | 10/16 ; 09 / 11 | Aucune | OK |
| 11 | 11-operateurs-domaines-autoadjonction.qmd | **Opérateurs, domaines et auto-adjonction** — Une formule différentielle suffit-elle à définir une observable ? | 11/16 ; 10 / 12 | 5 PNG préfixés 11- | OK |
| 12 | 12-theoreme-spectral-mesures.qmd | **Théorème spectral et mesures quantiques** — Comment diagonaliser lorsqu’une liste de vecteurs propres ne suffit plus ? | 12/16 ; 11 / 13 | 5 PNG préfixés 12- | OK |
| 13 | 13-position-impulsion-fourier.qmd | **Position, impulsion et transformée de Fourier** — Deux représentations d’un même état | 13/16 ; 12 / 14 | 6 PNG préfixés 13- | OK |
| 14 | 14-bases-impropres-x-p.qmd | **Bases impropres \(\lvert x\rangle\) et \(\lvert p\rangle\)** — Donner un sens précis aux écritures du spectre continu | 14/16 ; 13 / 15 | 7 PNG préfixés 14- | OK |
| 15 | 15-schrodinger-potentiels-1d.qmd | **Équation de Schrödinger et potentiels unidimensionnels** — Comment un potentiel transforme-t-il une onde quantique ? | 15/16 ; 14 / 16 | 8 PNG préfixés 15- | OK |
| 16 | 16-oscillateur-perturbations.qmd | **Oscillateur harmonique et théorie des perturbations** — Du modèle exactement soluble aux systèmes réels | 16/16 ; 15 / Accueil | 7 PNG préfixés 16- | OK |

## Anomalies trouvées

### Corrigées

- Accueil racine sans carte de la série complète.
- Absence de navigation précédent/suivant dans les seize carnets.
- Titres abrégés dans le menu global pour les carnets 03 à 05, 07 et 09 à 16.
- Ancienne entrée Bases_impropres_x_p.qmd, remplacée par le carnet 14 numéroté.
- Absence d’indication explicite de l’achèvement du premier cycle.
- Délimiteurs mathématiques fragiles sur les deux pages d’accueil : les formes inline `\(...\)` et display `\[...\]` ont été remplacées par les formes Quarto/Pandoc robustes `$...$` et `$$...$$`. Les expressions de somme spectrale, de Schrödinger, de Pauli, de Dirac et toutes les formules des cartes sont désormais transmises à MathJax.

### Non confirmées

- Aucun carnet manquant ou en double.
- Aucun lien local, lien séquentiel ou ancre cassé.
- Aucune image absente et aucune des 74 ressources MQ manifestement inutilisée.
- Aucun chemin absolu dépendant d’une machine.
- Aucune référence publiée à un carnet 00 ou 17.
- Aucune formulation publiée présentant la série comme en construction ou un carnet comme à écrire.
- Aucun artefact Quarto publié suivi : _site/, .quarto/ et les caches sont ignorés.

## Corrections effectuées

- Refonte de index.qmd avec en-tête, accès au carnet 01, vue d’ensemble, seize cartes descriptives, mode d’emploi et état de la collection.
- Réutilisation des trois mouvements explicitement nommés : deux états et contrôle cohérent ; systèmes composés et information quantique ; dimension infinie et représentations.
- Ajout de styles responsives dans la feuille existante, sans dépendance front-end.
- Ajout d’une navigation séquentielle de 01 à 16 et retour vers l’accueil aux extrémités.
- Harmonisation des titres MQ dans le menu global.
- Correction des délimiteurs MathJax sur `index.qmd` et sur la vue d’ensemble de Mécanique quantique I, sans modification du contenu pédagogique.
- Conservation du contenu pédagogique sans réécriture de fond.

## Points restant ouverts

- _drafts/Mécanique Quantique I/ contient deux artefacts historiques dont le nom mentionne un carnet 00 : 00-avant-que-le-spin-ait-un-nom.qmd et carnet-00-approche-experience.zip. Non suivis, non rendus et non liés, ils ont été laissés intacts afin de préserver les brouillons préexistants.
- Le contrôle mobile statique est concluant : viewport, cartes sur une colonne sous 700 px, actions pleine largeur et navigation empilée. Une capture Chromium à 390 px n’a pas pu démarrer faute de libglib-2.0.so.0 ; l’installation de dépendances système a été refusée pour éviter des changements persistants hors dépôt.
- Le contrôle responsive de cette passe confirme dans le HTML rendu la présence des nœuds MathJax (6 inline sur le portail, 49 inline et 17 display sur la vue MQ). Le contrôle visuel Chromium reste impossible dans cet environnement faute de bibliothèques graphiques système.

## Rendus et validations

- Rendu initial : **réussi**, 69 pages.
- Dernier rendu complet après correction MathJax : **réussi**, 69/69 pages. Le rapport Markdown reste une documentation du dépôt et n’est pas publié dans le site.
- Rendu de l’instantané Git indexé : **réussi sans avertissement**, 41 pages. Cet instantané exclut volontairement les nouveaux carnets de mathématiques et de mécanique analytique restés hors commit.
- Carnets MQ produits : **16/16**.
- Cartes de l’accueil : **16/16**.
- Navigations séquentielles : **16/16**.
- Liens, ancres et ressources locaux : **6 109**, aucun cassé.
- Liens, ancres et ressources de l’instantané indexé : **3 868**, aucun cassé.
- Dernier contrôle de liens après correction MathJax : **6 109**, aucun cassé.
- Références publiées à un carnet 00, 17 ou à Bases_impropres_x_p : **aucune**. Les identifiants techniques callout-17 générés par Quarto ne désignent pas un carnet.

Les rendus ont été dirigés vers /tmp afin de ne pas écraser les artefacts déjà modifiés dans le dépôt infra.

## Fichiers concernés

- index.qmd et styles/carnets-ens.css ;
- parties MQ de includes/carnets-nav.html et semestre-1/index.qmd ;
- vue d’ensemble et carnets 01 à 16 sous semestre-1/Licence_Mecanique_quantique_I/ ;
- suppression de l’ancien Bases_impropres_x_p.qmd ;
- 74 fichiers sous semestre-1/Licence_Mecanique_quantique_I/assets/ ;
- docs/AUDIT_MQ_V1.md.

Les modifications préexistantes relatives aux mathématiques, à la mécanique analytique, aux brouillons et au dépôt infra sont exclues du commit MQ.

## Fichiers inclus dans le commit sélectif

- `index.qmd` — délimiteurs MathJax des cartes et résumés de l’accueil ;
- `semestre-1/Licence_Mecanique_quantique_I/index.qmd` — délimiteurs MathJax de la vue d’ensemble ;
- `docs/AUDIT_MQ_V1.md` — rapport et résultats de validation finale.

Les modifications étrangères de `Licence_Mathematiques_pour_physiciens`, `Licence_Elements_de_mecanique_analytique`, `_drafts/`, de la navigation non-MQ et du dépôt d’infrastructure restent volontairement dans le working tree et hors commit.

## Commandes exécutées

    pwd
    git rev-parse --show-toplevel
    git branch --show-current
    git status --short
    rg --files
    git diff --stat
    SOURCE_DIR=/data/codex/carnets-ens OUTPUT_DIR=/tmp/carnets-ens-audit-initial \
      /home/jwam/workspace/infra/scripts/render-carnets-ens.sh
    SOURCE_DIR=/data/codex/carnets-ens OUTPUT_DIR=/tmp/carnets-ens-audit-final \
      /home/jwam/workspace/infra/scripts/render-carnets-ens.sh
    python3 /tmp/check_quarto_links.py /tmp/carnets-ens-audit-final
    rg -n -i 'carnet[- ]?00|carnet[- ]?17|00-[a-z]|17-[a-z]|Bases_impropres_x_p' \
      /tmp/carnets-ens-audit-final
    npx --yes playwright install chromium
    npx --yes playwright screenshot -b chromium --viewport-size "390,844" ...
    git checkout-index --all --prefix=/tmp/carnets-ens-staged2/
    SOURCE_DIR=/tmp/carnets-ens-staged2 OUTPUT_DIR=/tmp/carnets-ens-staged2-render \
      /home/jwam/workspace/infra/scripts/render-carnets-ens.sh
    python3 /tmp/check_quarto_links.py /tmp/carnets-ens-staged2-render
    git status --short
    git diff --stat
