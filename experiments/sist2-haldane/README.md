# Dirac Portal Haldane Test

Prototype jetable pour tester l'ergonomie du futur portail Dirac sur Haldane.

## Lancer

```bash
cd ~/workspace/infra/experiments/sist2-haldane
mkdir -p filebrowser/database filebrowser/config
docker compose up -d --build portal search-api filebrowser jupyterlab
```

Portail de test :

```text
http://<tailscale-ip-haldane>:8090
```

API de recherche :

```text
http://<tailscale-ip-haldane>:8091/api/search?q=fourier
```

JupyterLab :

```text
http://<tailscale-ip-haldane>:8888/lab
```

File Browser :

```text
http://<tailscale-ip-haldane>:8092
```

## Dossiers de test

Les fichiers de test sont dans :

```text
./documents
./codex
```

JupyterLab ouvre directement :

```text
./codex
```

File Browser expose :

```text
/srv/documents
/srv/codex
```

Dans ce prototype, File Browser et JupyterLab sont lances sans authentification.
Sur Dirac, les ports seront lies a l'IP Tailscale.

## Arreter

```bash
docker compose down
```
