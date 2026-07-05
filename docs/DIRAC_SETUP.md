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

Le script installe la base systeme, SSH, Tailscale, Docker et Codex CLI. Il
laisse volontairement l'authentification SSH par mot de passe active tant que
les cles SSH depuis le MacBook ne sont pas validees.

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
notebooks et projets actifs. Le portail ajoute aussi une note aleatoire sur un
Nobel de physique et peut generer un notebook Jupyter associe.
