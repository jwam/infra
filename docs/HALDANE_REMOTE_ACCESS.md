# Accès distant à Haldane

## Architecture

- iPhone avec Tailscale activé.
- Hôte Tailscale : `haldane`.
- Adresse Tailscale : `100.126.66.124`.
- Utilisateur SSH : `jwam`.
- Dépôt principal : `/home/jwam/workspace/infra`.

## Usages

- Termius sert aux commandes Linux directes via SSH.
- Codex mobile sert à piloter l’agent Codex sur le dépôt `infra`.

## Configuration Codex mobile

- Connexion : `haldane-tailscale`.
- Hôte : `100.126.66.124`.
- Port : `22`.
- Utilisateur : `jwam`.
- Projet cible : `/home/jwam/workspace/infra`.

## Diagnostics

```bash
hostname
whoami
pwd
git status
tailscale status
tailscale ip -4
codex --version
```

## Troubleshooting

- `Failed password for jwam from 100.111.157.41` signifie que l’iPhone atteint bien `haldane`, mais que le mot de passe est incorrect.
- `fatal: not a git repository` signifie que Codex n’est pas dans `/home/jwam/workspace/infra`.
- Si Tailscale ne répond pas, vérifier `tailscale status` et `tailscale ip -4`.

## À ne pas faire

- Ne pas exposer le port `22` sur Internet.
- Ne pas utiliser la connexion CLI `haldane remote-control` pour l’instant.
- Ne pas modifier `sshd_config` ou `ufw` depuis le mobile sans session de secours ouverte.
