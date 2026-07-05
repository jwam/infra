#!/usr/bin/env python3
import json
import mimetypes
import os
import posixpath
import re
import shutil
import subprocess
import sys
import time
import unicodedata
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, unquote, urlparse


ROOTS = {
    "documents": Path(os.environ.get("SEARCH_ROOT_DOCUMENTS", "/data/documents")),
    "codex": Path(os.environ.get("SEARCH_ROOT_CODEX", "/data/codex")),
}
PORT = int(os.environ.get("SEARCH_PORT", "8091"))
FD_BIN = os.environ.get("FD_BIN") or shutil.which("fd") or shutil.which("fdfind")
NOTEBOOK_DIR = "nobel-physics"

NOBEL_NOTEBOOKS = {
    "physics-1921-einstein": {
        "title": "Albert Einstein - Nobel de physique 1921",
        "summary": "Effet photoelectrique, quanta de lumiere et seuil en frequence.",
        "context": "Ce notebook prend le Nobel 1921 comme porte d'entree vers la naissance de la physique quantique experimentale.",
        "course": "Le point cle est la relation E = h f. Au-dessus d'une frequence seuil, un metal peut emettre des electrons. L'energie cinetique maximale depend lineairement de la frequence.",
        "equations": "$$E_{photon} = h f$$\n$$K_{max} = h f - \\phi$$\n$$e V_s = h f - \\phi$$",
        "links": [
            ["Nobel Prize summary", "https://www.nobelprize.org/prizes/physics/1921/summary/"],
            ["Nobel Prize presentation speech", "https://www.nobelprize.org/prizes/physics/1921/ceremony-speech/"],
        ],
        "plot_code": """import numpy as np\nimport matplotlib.pyplot as plt\nfrom ipywidgets import FloatSlider, interact\n\nh = 4.135667696e-15  # eV.s\n\ndef photoelectric(phi=2.3, fmin=4.0, fmax=12.0):\n    freq = np.linspace(fmin, fmax, 400) * 1e14\n    kinetic = np.maximum(h * freq - phi, 0)\n    threshold = phi / h / 1e14\n\n    plt.figure(figsize=(8, 4.5))\n    plt.plot(freq / 1e14, kinetic, lw=2)\n    plt.axvline(threshold, ls='--', color='crimson', label=f'seuil = {threshold:.2f} x 1e14 Hz')\n    plt.xlabel('Frequence (x 1e14 Hz)')\n    plt.ylabel('Energie cinetique max (eV)')\n    plt.title('Effet photoelectrique')\n    plt.grid(alpha=0.25)\n    plt.legend()\n    plt.show()\n\ninteract(photoelectric, phi=FloatSlider(value=2.3, min=1.5, max=4.0, step=0.1, description='travail phi'))\n""",
    },
    "physics-2012-haroche-wineland": {
        "title": "Haroche et Wineland - Nobel de physique 2012",
        "summary": "Mesure et manipulation de systemes quantiques individuels.",
        "context": "Ce notebook relie le Nobel 2012 aux oscillations de Rabi, a la mesure quantique et au controle coherent d'etats a deux niveaux.",
        "course": "Un systeme a deux niveaux pilote par un champ coherent presente des oscillations de population. Ces experiences sont centrales en information quantique et en metrologie.",
        "equations": "$$P_e(t) = \\sin^2(\\Omega t / 2)$$\n$$H = \\frac{\\hbar \\Omega}{2}\\sigma_x$$",
        "links": [
            ["Nobel Prize summary", "https://www.nobelprize.org/prizes/physics/2012/summary/"],
            ["Nobel Prize press release", "https://www.nobelprize.org/prizes/physics/2012/press-release/"],
        ],
        "plot_code": """import numpy as np\nimport matplotlib.pyplot as plt\nfrom ipywidgets import FloatSlider, interact\n\ndef rabi(omega=4.0, detuning=0.0):\n    t = np.linspace(0, 8, 600)\n    omega_eff = np.sqrt(omega**2 + detuning**2)\n    pe = (omega**2 / omega_eff**2) * np.sin(0.5 * omega_eff * t)**2\n\n    plt.figure(figsize=(8, 4.5))\n    plt.plot(t, pe, lw=2)\n    plt.xlabel('Temps arbitraire')\n    plt.ylabel('Population excitee')\n    plt.title('Oscillations de Rabi pour un systeme a deux niveaux')\n    plt.ylim(-0.02, 1.02)\n    plt.grid(alpha=0.25)\n    plt.show()\n\ninteract(\n    rabi,\n    omega=FloatSlider(value=4.0, min=0.5, max=8.0, step=0.25, description='Omega'),\n    detuning=FloatSlider(value=0.0, min=0.0, max=6.0, step=0.25, description='delta'),\n)\n""",
    },
    "physics-2017-ligo": {
        "title": "LIGO - Nobel de physique 2017",
        "summary": "Detection directe des ondes gravitationnelles.",
        "context": "Ce notebook prend la detection GW150914 comme point d'appui pour parler de relativite generale, interferometrie et traitement du signal.",
        "course": "Une fusion de trous noirs produit un signal en chirp: frequence et amplitude augmentent ensemble jusqu'au merger. LIGO detecte ce signal par interference laser.",
        "equations": "$$h(t) \\approx A(t) \\cos(\\phi(t))$$\n$$f(t) = \\frac{1}{2\\pi}\\frac{d\\phi}{dt}$$",
        "links": [
            ["Nobel Prize summary", "https://www.nobelprize.org/prizes/physics/2017/summary/"],
            ["PRL discovery paper", "https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.116.061102"],
        ],
        "plot_code": """import numpy as np\nimport matplotlib.pyplot as plt\nfrom ipywidgets import FloatSlider, interact\n\ndef chirp(duration=2.0, f0=20.0, f1=220.0):\n    t = np.linspace(0, duration, 2000)\n    tau = t / duration\n    freq = f0 + (f1 - f0) * tau**2\n    phase = 2 * np.pi * np.cumsum(freq) * (t[1] - t[0])\n    envelope = 0.15 + 0.85 * tau**3\n    signal = envelope * np.sin(phase)\n\n    fig, axes = plt.subplots(2, 1, figsize=(9, 5.5), sharex=True)\n    axes[0].plot(t, signal, lw=1.6)\n    axes[0].set_ylabel('h(t) arbitraire')\n    axes[0].set_title('Signal chirp simplifie')\n    axes[0].grid(alpha=0.25)\n    axes[1].plot(t, freq, color='crimson', lw=2)\n    axes[1].set_xlabel('Temps (s)')\n    axes[1].set_ylabel('Frequence (Hz)')\n    axes[1].grid(alpha=0.25)\n    plt.show()\n\ninteract(\n    chirp,\n    duration=FloatSlider(value=2.0, min=0.8, max=5.0, step=0.2, description='duree'),\n    f0=FloatSlider(value=20.0, min=5.0, max=60.0, step=1.0, description='f0'),\n    f1=FloatSlider(value=220.0, min=80.0, max=400.0, step=5.0, description='f1'),\n)\n""",
    },
    "physics-2022-entanglement": {
        "title": "Aspect, Clauser, Zeilinger - Nobel de physique 2022",
        "summary": "Intrication quantique et tests des inegalites de Bell.",
        "context": "Ce notebook relie le Nobel 2022 a une version simple du test CHSH et a la geometrie des correlations entre mesures polarisees.",
        "course": "Des mesures sur des paires intriquees montrent des correlations incompatibles avec certaines theories a variables cachees locales. Le cadre CHSH donne un test quantitatif.",
        "equations": "$$E(a,b) = \\cos(2(a-b))$$\n$$S = E(a,b) - E(a,b') + E(a',b) + E(a',b')$$",
        "links": [
            ["Nobel Prize summary", "https://www.nobelprize.org/prizes/physics/2022/summary/"],
            ["Nobel Prize press release", "https://www.nobelprize.org/prizes/physics/2022/press-release/"],
        ],
        "plot_code": """import numpy as np\nimport matplotlib.pyplot as plt\nfrom ipywidgets import FloatSlider, interact\n\ndef chsh(a=0.0, ap=45.0, b=22.5, bp=67.5):\n    def E(x, y):\n        return np.cos(np.deg2rad(2 * (x - y)))\n\n    s = E(a, b) - E(a, bp) + E(ap, b) + E(ap, bp)\n    theta = np.linspace(0, 180, 400)\n    corr = np.cos(np.deg2rad(2 * (theta - b)))\n\n    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5))\n    axes[0].plot(theta, corr, lw=2)\n    axes[0].axvline(a, ls='--', color='tab:blue', label='a')\n    axes[0].axvline(ap, ls='--', color='tab:orange', label=\"a'\")\n    axes[0].set_xlabel('Angle (deg)')\n    axes[0].set_ylabel('Correlation E(theta, b)')\n    axes[0].grid(alpha=0.25)\n    axes[0].legend()\n    axes[1].bar(['S'], [s], color='seagreen')\n    axes[1].axhline(2, color='crimson', ls='--', label='borne locale')\n    axes[1].axhline(2 * np.sqrt(2), color='black', ls=':', label='borne quantique')\n    axes[1].set_ylim(-3.2, 3.2)\n    axes[1].set_title(f'CHSH S = {s:.3f}')\n    axes[1].legend()\n    plt.show()\n\ninteract(\n    chsh,\n    a=FloatSlider(value=0.0, min=0.0, max=180.0, step=1.0),\n    ap=FloatSlider(value=45.0, min=0.0, max=180.0, step=1.0),\n    b=FloatSlider(value=22.5, min=0.0, max=180.0, step=1.0),\n    bp=FloatSlider(value=67.5, min=0.0, max=180.0, step=1.0),\n)\n""",
    },
    "physics-2023-attosecond": {
        "title": "Agostini, Krausz, L'Huillier - Nobel de physique 2023",
        "summary": "Impulsions attosecondes et dynamique electronique ultrarapide.",
        "context": "Ce notebook introduit l'idee d'impulsions ultracourtes et leur utilite pour sonder le mouvement electronique sur des echelles de temps extremes.",
        "course": "Une impulsion attoseconde peut etre vue comme une onde porteuse a haute frequence multipliee par une enveloppe tres courte. Le contenu spectral et temporel sont intimement lies.",
        "equations": "$$E(t) = E_0 e^{-t^2 / (2\\tau^2)} \\cos(\\omega t + \\phi)$$\n$$\\Delta t \\cdot \\Delta \\omega \\gtrsim \\frac{1}{2}$$",
        "links": [
            ["Nobel Prize summary", "https://www.nobelprize.org/prizes/physics/2023/summary/"],
            ["Nobel Prize press release", "https://www.nobelprize.org/prizes/physics/2023/press-release/"],
        ],
        "plot_code": """import numpy as np\nimport matplotlib.pyplot as plt\nfrom ipywidgets import FloatSlider, interact\n\ndef pulse(cycles=8.0, width=250.0, phase=0.0):\n    t = np.linspace(-1200, 1200, 4000)\n    omega = 2 * np.pi * cycles / 1200.0\n    envelope = np.exp(-(t**2) / (2 * width**2))\n    field = envelope * np.cos(omega * t + phase)\n\n    plt.figure(figsize=(9, 4.5))\n    plt.plot(t, field, lw=1.8)\n    plt.xlabel('Temps (as, echelle schematique)')\n    plt.ylabel('Champ electrique normalise')\n    plt.title('Impulsion ultracourte simplifiee')\n    plt.grid(alpha=0.25)\n    plt.show()\n\ninteract(\n    pulse,\n    cycles=FloatSlider(value=8.0, min=2.0, max=20.0, step=1.0, description='cycles'),\n    width=FloatSlider(value=250.0, min=80.0, max=500.0, step=20.0, description='largeur'),\n    phase=FloatSlider(value=0.0, min=0.0, max=6.28, step=0.1, description='phase'),\n)\n""",
    },
}


def normalize(value):
    value = unicodedata.normalize("NFKD", value)
    value = "".join(char for char in value if not unicodedata.combining(char))
    return value.lower()


def fuzzy_score(query, text, name):
    query = normalize(query.strip())
    text = normalize(text)
    name = normalize(name)

    if not query:
        return 1

    tokens = [token for token in re.split(r"\s+", query) if token]
    if not tokens:
        return 1

    score = 0
    for token in tokens:
        if token in name:
            score += 90
        elif token in text:
            score += 50
        else:
            cursor = 0
            matched = 0
            for char in token:
                index = text.find(char, cursor)
                if index == -1:
                    break
                matched += 1
                cursor = index + 1
            if matched != len(token):
                return 0
            score += 16 + matched

    score -= min(text.count("/") * 2, 16)
    return score


def safe_relative(root, relative_path):
    decoded = unquote(relative_path)
    normalized = posixpath.normpath(decoded).lstrip("/")
    candidate = (root / normalized).resolve()
    root_resolved = root.resolve()
    if candidate == root_resolved or root_resolved not in candidate.parents:
        raise ValueError("invalid path")
    return candidate, normalized


def fd_candidates(root):
    if not FD_BIN:
        for path in root.rglob("*"):
            if path.is_file():
                yield path
        return

    completed = subprocess.run(
        [FD_BIN, "--hidden", "--color=never", "--type", "f", ".", str(root)],
        check=False,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=8,
    )

    if completed.returncode not in (0, 1):
        raise RuntimeError(completed.stderr.strip() or "fd failed")

    for line in completed.stdout.splitlines():
        if line:
            yield Path(line)


def search(query, scope, limit):
    scopes = list(ROOTS) if scope == "all" else [scope]
    rows = []

    for root_name in scopes:
        root = ROOTS.get(root_name)
        if not root or not root.exists():
            continue

        for path in fd_candidates(root):
            try:
                stat = path.stat()
                relative = path.relative_to(root)
            except (OSError, ValueError):
                continue

            rel_text = str(relative)
            score = fuzzy_score(query, rel_text, path.name)
            if score <= 0:
                continue

            suffix = path.suffix[1:].lower() if path.suffix else ""
            encoded_path = quote(rel_text)
            rows.append(
                {
                    "root": root_name,
                    "path": rel_text,
                    "name": path.name,
                    "extension": suffix,
                    "size": stat.st_size,
                    "mtime": int(stat.st_mtime),
                    "score": score,
                    "url": f"/api/file/{root_name}/{encoded_path}",
                }
            )

    rows.sort(key=lambda row: (-row["score"], -row["mtime"], row["path"]))
    return rows[:limit]


def markdown_cell(source):
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": source,
    }


def code_cell(source):
    return {
        "cell_type": "code",
        "metadata": {},
        "execution_count": None,
        "outputs": [],
        "source": source,
    }


def build_notebook(entry):
    links = "\n".join(f"- [{label}]({url})" for label, url in entry["links"])
    cells = [
        markdown_cell(
            f"# {entry['title']}\n\n"
            f"## Mise en contexte\n{entry['context']}\n\n"
            f"## Cours\n{entry['course']}\n\n"
            f"## Equations\n{entry['equations']}\n\n"
            f"## Articles importants\n{links}\n"
        ),
        code_cell(
            "import numpy as np\n"
            "import matplotlib.pyplot as plt\n"
            "plt.style.use('seaborn-v0_8-whitegrid')\n"
        ),
        code_cell(entry["plot_code"]),
    ]
    return {
        "cells": cells,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3",
            },
            "language_info": {
                "name": "python",
            },
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }


def create_notebook(slug):
    entry = NOBEL_NOTEBOOKS.get(slug)
    if not entry:
        raise KeyError("unknown slug")

    codex_root = ROOTS["codex"]
    target_dir = codex_root / NOTEBOOK_DIR
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / f"{slug}.ipynb"
    notebook = build_notebook(entry)
    target.write_text(json.dumps(notebook, ensure_ascii=False, indent=2), encoding="utf-8")
    relative = target.relative_to(codex_root).as_posix()
    return {
        "ok": True,
        "slug": slug,
        "title": entry["title"],
        "path": relative,
        "jupyter_path": quote(relative),
    }


class Handler(BaseHTTPRequestHandler):
    server_version = "DiracSearch/0.1"

    def send_json(self, payload, status=HTTPStatus.OK):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(HTTPStatus.NO_CONTENT)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_POST(self):
        parsed = urlparse(self.path)

        if parsed.path != "/api/nobel-notebook":
            self.send_error(HTTPStatus.NOT_FOUND)
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length) or b"{}")
            slug = payload.get("slug", "")
            response = create_notebook(slug)
            self.send_json(response, HTTPStatus.CREATED)
        except KeyError:
            self.send_json({"error": "unknown slug"}, HTTPStatus.BAD_REQUEST)
        except json.JSONDecodeError:
            self.send_json({"error": "invalid json"}, HTTPStatus.BAD_REQUEST)
        except Exception as error:
            self.send_json({"error": str(error)}, HTTPStatus.INTERNAL_SERVER_ERROR)

    def do_GET(self):
        parsed = urlparse(self.path)

        if parsed.path == "/api/health":
            self.send_json(
                {
                    "ok": True,
                    "fd": FD_BIN,
                    "roots": {k: str(v) for k, v in ROOTS.items()},
                    "nobel_notebooks": sorted(NOBEL_NOTEBOOKS),
                }
            )
            return

        if parsed.path == "/api/search":
            params = parse_qs(parsed.query)
            query = params.get("q", [""])[0]
            scope = params.get("scope", ["all"])[0]
            if scope not in ("all", *ROOTS.keys()):
                self.send_json({"error": "invalid scope"}, HTTPStatus.BAD_REQUEST)
                return

            try:
                limit = max(1, min(int(params.get("limit", ["40"])[0]), 200))
                started = time.time()
                results = search(query, scope, limit)
                self.send_json(
                    {
                        "query": query,
                        "scope": scope,
                        "results": results,
                        "ms": int((time.time() - started) * 1000),
                    }
                )
            except Exception as error:
                self.send_json({"error": str(error)}, HTTPStatus.INTERNAL_SERVER_ERROR)
            return

        if parsed.path.startswith("/api/file/"):
            parts = parsed.path.split("/", 4)
            if len(parts) != 5:
                self.send_error(HTTPStatus.NOT_FOUND)
                return

            root_name = parts[3]
            root = ROOTS.get(root_name)
            if not root:
                self.send_error(HTTPStatus.NOT_FOUND)
                return

            try:
                path, _ = safe_relative(root, parts[4])
            except ValueError:
                self.send_error(HTTPStatus.BAD_REQUEST)
                return

            if not path.is_file():
                self.send_error(HTTPStatus.NOT_FOUND)
                return

            content_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(path.stat().st_size))
            self.send_header("Content-Disposition", f'inline; filename="{path.name}"')
            self.end_headers()
            with path.open("rb") as handle:
                shutil.copyfileobj(handle, self.wfile)
            return

        self.send_error(HTTPStatus.NOT_FOUND)

    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))


def self_test(query):
    print(json.dumps({"results": search(query, "all", 20)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--self-test":
        self_test(sys.argv[2])
        raise SystemExit(0)

    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print(f"Dirac search API listening on 0.0.0.0:{PORT}; fd={FD_BIN}", flush=True)
    server.serve_forever()
