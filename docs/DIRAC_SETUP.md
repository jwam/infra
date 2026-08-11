# Installation de Dirac

## Cible

- Machine : `dirac`, NUC dedie a Ulygaufre.
- Utilisateur Linux : `ulygaufre`.
- OS cible : Debian stable headless, actuellement Debian 13 `trixie`.
- Materiel : 32 GB RAM, SSD NVMe 1 TB, SSD SATA 2 TB.
- Acces distant : SSH via Tailscale depuis l'iPhone et le MacBook.
- Usage principal : lancer et suivre des taches Codex sur `dirac`.

## Sources externes verifiees

- Debian stable : https://www.debian.org/releases/
- Debian netinst : https://www.debian.org/distrib/netinst
- Tailscale Debian `trixie` : https://pkgs.tailscale.com/stable/#debian
- Codex CLI : https://github.com/openai/codex
- Quarto CLI : https://github.com/quarto-dev/quarto-cli/releases/tag/v1.9.38

## Installation Debian

Telecharger l'image Debian `amd64` netinst depuis la page officielle Debian.

Pendant l'installation :

- Choisir le hostname `dirac`.
- Creer l'utilisateur `ulygaufre`.
- Ne pas selectionner d'environnement desktop.
- Selectionner `SSH server` et `standard system utilities`.
- Installer le systeme sur le SSD NVMe 1 TB.
- Garder le SSD SATA 2 TB non critique au premier boot; il sera monte ensuite proprement.

Le point important est d'avoir une session locale fonctionnelle sur `dirac`
avant de basculer en usage distant.

## Bootstrap apres premier boot

Se connecter localement en tant que `ulygaufre`, puis installer Git :

```bash
sudo apt update
sudo apt install -y git ca-certificates curl
```

Cloner ce depot :

```bash
mkdir -p ~/workspace
git clone git@github.com:jwam/infra.git ~/workspace/infra
cd ~/workspace/infra
```

Si le clone SSH GitHub n'est pas encore autorise depuis `dirac`, ajouter
d'abord une cle SSH de `ulygaufre` a GitHub ou cloner par une methode temporaire
equivalente.

Lancer le bootstrap reproductible :

```bash
TARGET_HOSTNAME=dirac TARGET_USER=ulygaufre ./bootstrap/install-server.sh
```

Le script installe la base systeme, SSH, Tailscale, Docker, Quarto `1.9.38` et
Codex CLI. La version Quarto et le SHA-256 de son paquet Debian sont epingles
dans `bootstrap/install-quarto.sh`, afin que Haldane et Dirac utilisent le meme
moteur de rendu.

Le bootstrap laisse volontairement l'authentification SSH par mot de passe
active tant que les cles SSH depuis le MacBook ne sont pas validees.

Pour installer ou reparer uniquement Quarto sur un Dirac deja configure :

```bash
cd ~/workspace/infra
./bootstrap/install-quarto.sh
quarto --version
quarto check
```

## Activation Tailscale

Sur `dirac` :

```bash
sudo tailscale up --hostname dirac
tailscale status
tailscale ip -4
```

Depuis le MacBook, ajouter une entree SSH concrete :

```sshconfig
Host dirac
  HostName dirac
  User ulygaufre
  IdentityFile ~/.ssh/id_ed25519
```

Puis tester :

```bash
ssh dirac
```

Depuis l'iPhone, utiliser la meme cible Tailscale `dirac` dans Termius ou
l'application SSH equivalente.

## Codex sur Dirac

Codex CLI doit etre installe sur `dirac` et disponible dans le shell de
`ulygaufre` :

```bash
codex --version
```

Sur une machine headless, utiliser l'authentification par code appareil :

```bash
codex login --device-auth
```

Pour lancer une session dans le depot :

```bash
cd ~/workspace/infra
codex
```

Pour une commande non interactive :

```bash
cd ~/workspace/infra
codex exec "Resume l'etat de ce depot"
```

Pour que l'application Codex sur MacBook voie `dirac` comme hote SSH, il faut
que `ssh dirac` fonctionne depuis le MacBook et que la commande `codex` soit
disponible sur le `PATH` de `ulygaufre` sur `dirac`.

## Validation

Executer sur `dirac` :

```bash
hostname
whoami
lsblk
free -h
df -h
systemctl status ssh --no-pager
tailscale status
tailscale ip -4
docker --version
docker compose version
quarto --version
quarto check
codex --version
```

Executer depuis le MacBook :

```bash
ssh dirac hostname
ssh dirac 'cd ~/workspace/infra && git status --short'
```

## Disque SATA 2 TB

Apres validation de l'acces distant, identifier le disque :

```bash
lsblk -f
```

Le montage permanent du SATA doit etre fait apres confirmation du nom du
device et de l'usage voulu, par exemple `/srv`, `/data` ou `/home/ulygaufre/data`.
Ne pas formater ce disque sans verifier deux fois qu'il s'agit bien du SSD SATA
2 TB et non du NVMe systeme.

## Portail Dirac

Une fois le SSD SATA monte en `/data`, lancer le portail :

```bash
cd ~/workspace/infra
TARGET_USER=ulygaufre ./bootstrap/install-dirac-portal.sh
```

Le script prepare uniquement les dossiers suivants :

```text
/data/documents
/data/codex
```

Puis il lance trois services Docker accessibles via Tailscale :

```text
http://<tailscale-ip-dirac>:8090      # portail
http://<tailscale-ip-dirac>:8092      # File Browser
http://<tailscale-ip-dirac>:8888/lab  # JupyterLab
```

`/data/documents` est un fourre-tout non structure. `/data/codex` contient les
notebooks et projets actifs. Le portail ajoute aussi un explorateur des Nobel
de physique par annee avec un lien de lecture pedagogique.

## Sources et rendu des Carnets ENS

Le depot `infra` contient deux arborescences distinctes :

```text
services/dirac-portal/carnets-ens-source  # sources Quarto .qmd
services/dirac-portal/portal/carnets-ens  # site HTML genere
```

Le miroir GitHub contient les 71 pages Quarto publiees. Les brouillons
`_drafts`, les metadonnees Git et les caches ne sont pas publies dans ce depot.

Apres un `git pull --ff-only`, verifier les deux arborescences :

```bash
cd ~/workspace/infra
find services/dirac-portal/carnets-ens-source -type f -name '*.qmd' | wc -l
find services/dirac-portal/portal/carnets-ens -type f -name '*.html' | wc -l
```

Si `/data/codex/carnets-ens` n'existe pas encore, initialiser la copie de
travail :

```bash
sudo install -d -m 0755 -o ulygaufre -g ulygaufre /data/codex/carnets-ens
cp -a services/dirac-portal/carnets-ens-source/. /data/codex/carnets-ens/
```

Si la destination existe deja, la comparer avant toute copie afin de ne pas
ecraser un travail local :

```bash
diff -qr \
  services/dirac-portal/carnets-ens-source \
  /data/codex/carnets-ens | sed -n '1,120p'
```

Enfin, valider Quarto et les sources sans modifier le site suivi par Git :

```bash
SOURCE_DIR=/data/codex/carnets-ens \
OUTPUT_DIR=/tmp/carnets-ens-dirac-test \
./scripts/render-carnets-ens.sh
```
