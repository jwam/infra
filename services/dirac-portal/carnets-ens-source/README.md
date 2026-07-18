# Miroir des sources Carnets ENS

Ce répertoire est le miroir de transfert GitHub des sources Quarto maintenues
sur Haldane dans `/data/codex/carnets-ens`.

Le miroir exclut volontairement les métadonnées Git, `_drafts`, les caches
Quarto et Jupyter, ainsi que la sortie générée `_site`. Le site rendu est stocké
séparément dans `../portal/carnets-ens`.

Après avoir récupéré `infra` sur Dirac, les sources sont immédiatement
disponibles ici. Pour travailler depuis le disque de données, les copier après
avoir vérifié la destination :

```bash
cd ~/workspace/infra
mkdir -p /data/codex/carnets-ens
cp -a services/dirac-portal/carnets-ens-source/. /data/codex/carnets-ens/
```

Cette commande ne supprime aucun fichier déjà présent dans la destination.
