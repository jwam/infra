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
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)

        if parsed.path == "/api/health":
            self.send_json(
                {
                    "ok": True,
                    "fd": FD_BIN,
                    "roots": {key: str(value) for key, value in ROOTS.items()},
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
