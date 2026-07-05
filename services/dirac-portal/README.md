# Dirac Portal

Portail minimal pour Dirac :

- recherche de fichiers dans `/data/documents` et `/data/codex` ;
- File Browser pour importer, deplacer et telecharger des fichiers ;
- JupyterLab pour travailler sur les notebooks de `/data/codex` ;
- note aleatoire sur un Nobel de physique avec lien officiel ;
- bouton pour generer un notebook Jupyter sur ce Nobel, avec contexte, equations et plot interactif.

## Chemins

```text
/data/documents
/data/codex
```

`/data/documents` est volontairement un fourre-tout non structure. La recherche
indexe recursivement les noms et chemins, sans imposer d'organisation.

## Lancer sur Dirac

Depuis Dirac :

```bash
cd ~/workspace/infra
TARGET_USER=ulygaufre ./bootstrap/install-dirac-portal.sh
```

Le script refuse de continuer si `/data` n'est pas un point de montage, afin
d'eviter d'ecrire par erreur sur le disque systeme.

## URLs

Remplacer `<tailscale-ip-dirac>` par la sortie de `tailscale ip -4`.

```text
http://<tailscale-ip-dirac>:8090
http://<tailscale-ip-dirac>:8092
http://<tailscale-ip-dirac>:8888/lab
```

## Securite

Les ports Docker sont lies a l'IP Tailscale de Dirac, pas a toutes les
interfaces. Ne pas exposer ces ports sur Internet.

File Browser et JupyterLab sont sans authentification dans cette premiere
version, pour garder l'usage fluide sur le tailnet. Si le tailnet accueille des
machines non familiales, ajouter une authentification avant usage reel.
