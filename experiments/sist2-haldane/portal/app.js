const form = document.querySelector("#search-form");
const input = document.querySelector("#search-input");
const scope = document.querySelector("#scope-select");
const results = document.querySelector("#results");
const meta = document.querySelector("#search-meta");
const filebrowserLink = document.querySelector("#filebrowser-link");
const jupyterLink = document.querySelector("#jupyter-link");
const factTitle = document.querySelector("#fact-title");
const factBody = document.querySelector("#fact-body");
const factLink = document.querySelector("#fact-link");
const factNotebook = document.querySelector("#fact-notebook");
const factStatus = document.querySelector("#fact-status");

let timer = null;
let controller = null;

const labels = {
  documents: "DOC",
  codex: "CODE"
};

const facts = [
  {
    slug: "physics-1921-einstein",
    title: "1921 - Einstein et l'effet photoelectrique",
    body: "Le Nobel 1921 recompense l'explication de l'effet photoelectrique. C'est une porte d'entree concrete vers la quantification de la lumiere, l'energie hf et le lien entre mesure experimentale et modele theorique.",
    learnUrl: "https://www.nobelprize.org/prizes/physics/1921/summary/"
  },
  {
    slug: "physics-2012-haroche-wineland",
    title: "2012 - Haroche et Wineland, les systemes quantiques individuels",
    body: "Le Nobel 2012 marque une etape cle dans le controle d'objets quantiques uniques. C'est un excellent point d'entree vers les oscillations de Rabi, la mesure quantique et l'information quantique experimentale.",
    learnUrl: "https://www.nobelprize.org/prizes/physics/2012/summary/"
  },
  {
    slug: "physics-2017-ligo",
    title: "2017 - LIGO et les ondes gravitationnelles",
    body: "Le Nobel 2017 consacre la detection directe des ondes gravitationnelles. Cela relie relativite generale, traitement du signal et astrophysique observationnelle dans un meme recit scientifique.",
    learnUrl: "https://www.nobelprize.org/prizes/physics/2017/summary/"
  },
  {
    slug: "physics-2022-entanglement",
    title: "2022 - Aspect, Clauser, Zeilinger et l'intrication",
    body: "Le Nobel 2022 s'appuie sur des tests de Bell et sur l'intrication quantique. C'est un pivot naturel pour parler de correlations, d'inegalites CHSH et d'information quantique.",
    learnUrl: "https://www.nobelprize.org/prizes/physics/2022/summary/"
  },
  {
    slug: "physics-2023-attosecond",
    title: "2023 - Les impulsions attosecondes",
    body: "Le Nobel 2023 ouvre la porte aux dynamiques ultrarapides de l'electron. Le sujet est ideal pour relier onde electromagnetique, enveloppe temporelle et echelles de temps extremes.",
    learnUrl: "https://www.nobelprize.org/prizes/physics/2023/summary/"
  }
];

let currentFact = facts[0];

function serviceUrl(port, path = "") {
  return `${window.location.protocol}//${window.location.hostname}:${port}${path}`;
}

function setupServiceLinks() {
  filebrowserLink.href = serviceUrl(8092);
  jupyterLink.href = serviceUrl(8888, "/lab");
}

function setupFact() {
  currentFact = facts[Math.floor(Math.random() * facts.length)];
  factTitle.textContent = currentFact.title;
  factBody.textContent = currentFact.body;
  factLink.href = currentFact.learnUrl;
  factStatus.textContent = "";
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function encodePath(path) {
  return path
    .split("/")
    .filter(Boolean)
    .map(encodeURIComponent)
    .join("/");
}

function fileBrowserFolderUrl(item) {
  const parentPath = item.path.includes("/")
    ? item.path.split("/").slice(0, -1).join("/")
    : "";
  const folderPath = encodePath([item.root, parentPath].filter(Boolean).join("/"));
  return serviceUrl(8092, `/files/${folderPath}`);
}

function formatSize(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / 1024 / 1024).toFixed(1)} MB`;
}

async function createNotebook() {
  if (!currentFact) {
    return;
  }

  factNotebook.disabled = true;
  factStatus.textContent = "Generation du notebook...";

  try {
    let response = await fetch("/api/nobel-notebook", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ slug: currentFact.slug })
    });

    if (response.status === 502 || response.status === 503 || response.status === 504) {
      response = await fetch(serviceUrl(8091, "/api/nobel-notebook"), {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({ slug: currentFact.slug })
      });
    }

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }

    const data = await response.json();
    factStatus.textContent = "Notebook cree. Ouverture dans JupyterLab...";
    window.open(serviceUrl(8888, `/lab/tree/${data.jupyter_path}`), "_blank", "noopener");
  } catch (error) {
    factStatus.textContent = `Echec generation notebook: ${error.message}`;
  } finally {
    factNotebook.disabled = false;
  }
}

function render(items, query) {
  results.innerHTML = "";

  if (!query.trim()) {
    meta.textContent = "Tape une recherche pour explorer les fichiers.";
    return;
  }

  meta.textContent = `${items.length} resultat${items.length > 1 ? "s" : ""}`;

  if (!items.length) {
    results.innerHTML = `<div class="result">Aucun fichier trouve.</div>`;
    return;
  }

  const fragment = document.createDocumentFragment();
  for (const item of items) {
    const result = document.createElement("article");
    result.className = "result";
    result.innerHTML = `
      <span class="result-icon">${escapeHtml(labels[item.root] || "FILE")}</span>
      <span class="result-body">
        <a class="result-title" href="${escapeHtml(item.url)}" target="_blank" rel="noopener">${escapeHtml(item.name)}</a>
        <span class="result-path">/${escapeHtml(item.root)}/${escapeHtml(item.path)}</span>
      </span>
        <span class="result-meta">${escapeHtml(item.extension || "file")}<br>${formatSize(item.size)}</span>
      <span class="result-actions">
        <a href="${escapeHtml(item.url)}" target="_blank" rel="noopener">Ouvrir</a>
        <a href="${escapeHtml(fileBrowserFolderUrl(item))}" target="_blank" rel="noopener">Dossier</a>
      </span>
    `;
    fragment.appendChild(result);
  }
  results.appendChild(fragment);
}

async function searchNow() {
  const query = input.value;
  const selectedScope = scope.value;

  if (controller) controller.abort();
  controller = new AbortController();

  if (!query.trim()) {
    render([], query);
    return;
  }

  meta.textContent = "Recherche...";

  const params = new URLSearchParams({
    q: query,
    scope: selectedScope,
    limit: "40"
  });

  try {
    let response = await fetch(`/api/search?${params}`, {
      signal: controller.signal
    });

    if (response.status === 502 || response.status === 503 || response.status === 504) {
      response = await fetch(serviceUrl(8091, `/api/search?${params}`), {
        signal: controller.signal
      });
    }

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }

    const data = await response.json();
    render(data.results || [], query);
  } catch (error) {
    if (error.name === "AbortError") return;
    meta.textContent = `Erreur recherche: ${error.message}`;
  }
}

function scheduleSearch() {
  clearTimeout(timer);
  timer = setTimeout(searchNow, 140);
}

setupServiceLinks();
setupFact();

form.addEventListener("submit", (event) => {
  event.preventDefault();
  searchNow();
});

input.addEventListener("input", scheduleSearch);
scope.addEventListener("change", searchNow);
factNotebook.addEventListener("click", createNotebook);
