const form = document.querySelector("#search-form");
const input = document.querySelector("#search-input");
const scope = document.querySelector("#scope-select");
const results = document.querySelector("#results");
const meta = document.querySelector("#search-meta");
const filebrowserLink = document.querySelector("#filebrowser-link");
const jupyterLink = document.querySelector("#jupyter-link");
const filebrowserNavLink = document.querySelector("#filebrowser-nav-link");
const jupyterNavLink = document.querySelector("#jupyter-nav-link");
const factTitle = document.querySelector("#fact-title");
const factBody = document.querySelector("#fact-body");
const factMeta = document.querySelector("#fact-meta");
const factLink = document.querySelector("#fact-link");
const nobelForm = document.querySelector("#nobel-form");
const nobelYear = document.querySelector("#nobel-year");
const nobelPrev = document.querySelector("#nobel-prev");
const nobelNext = document.querySelector("#nobel-next");

let timer = null;
let controller = null;
let currentNobelYear = null;
let nobelDataset = [];

const labels = {
  documents: "DOC",
  codex: "CODE"
};

function serviceUrl(port, path = "") {
  return `${window.location.protocol}//${window.location.hostname}:${port}${path}`;
}

function setupServiceLinks() {
  const filebrowserUrl = serviceUrl(8092);
  const jupyterUrl = serviceUrl(8888, "/lab");

  if (filebrowserLink) filebrowserLink.href = filebrowserUrl;
  if (jupyterLink) jupyterLink.href = jupyterUrl;
  if (filebrowserNavLink) filebrowserNavLink.href = filebrowserUrl;
  if (jupyterNavLink) jupyterNavLink.href = jupyterUrl;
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

async function fetchWithSearchApiFallback(path, options = {}) {
  let response;

  try {
    response = await fetch(path, options);
  } catch (error) {
    response = null;
    if (error.name === "AbortError") {
      throw error;
    }
  }

  if (response?.ok) {
    return response;
  }

  if (response && response.status < 500) {
    return response;
  }

  return fetch(serviceUrl(8091, path), options);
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
    const response = await fetchWithSearchApiFallback(`/api/search?${params}`, {
      signal: controller.signal
    });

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

function laureatesText(yearEntry) {
  if (!yearEntry.awarded || !yearEntry.laureates.length) {
    return "";
  }

  const parts = yearEntry.laureates.map((laureate) => {
    const descriptor = (laureate.descriptor || "").trim();
    if (!descriptor) {
      return laureate.name;
    }
    return `${laureate.name} (${descriptor})`;
  });

  return `Laureats : ${parts.join(" ; ")}`;
}

function yearIndex(year) {
  return nobelDataset.findIndex((entry) => entry.year === year);
}

function updateNobelNavState() {
  const index = yearIndex(currentNobelYear);
  nobelPrev.disabled = index <= 0;
  nobelNext.disabled = index === -1 || index >= nobelDataset.length - 1;
}

function renderNobelYear(year) {
  const entry = nobelDataset.find((item) => item.year === year);
  if (!entry) {
    return;
  }

  currentNobelYear = year;
  nobelYear.value = String(year);
  factTitle.textContent = entry.title;
  factBody.textContent = entry.summary;
  const metaText = laureatesText(entry);
  factMeta.textContent = metaText;
  factMeta.hidden = !metaText;
  factLink.href = entry.learnUrl;
  updateNobelNavState();
}

function shiftNobelYear(delta) {
  const index = yearIndex(currentNobelYear);
  const nextIndex = index + delta;
  if (nextIndex < 0 || nextIndex >= nobelDataset.length) {
    return;
  }
  renderNobelYear(nobelDataset[nextIndex].year);
}

async function setupNobelExplorer() {
  try {
    const response = await fetch("nobel-physics.json?v=20260705f", { cache: "no-store" });
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }

    const payload = await response.json();
    nobelDataset = payload.years || [];
    if (!nobelDataset.length) {
      throw new Error("empty dataset");
    }

    nobelYear.innerHTML = nobelDataset
      .map((entry) => `<option value="${entry.year}">${entry.year}</option>`)
      .join("");

    renderNobelYear(nobelDataset[nobelDataset.length - 1].year);
  } catch (error) {
    factTitle.textContent = "Nobel de physique";
    factBody.textContent = `Impossible de charger les donnees Nobel: ${error.message}`;
    factMeta.textContent = "";
    factLink.href = "https://www.nobelprize.org/prizes/physics/";
    nobelPrev.disabled = true;
    nobelNext.disabled = true;
  }
}

setupServiceLinks();
setupNobelExplorer();

form.addEventListener("submit", (event) => {
  event.preventDefault();
  searchNow();
});

input.addEventListener("input", scheduleSearch);
scope.addEventListener("change", searchNow);
nobelForm.addEventListener("submit", (event) => {
  event.preventDefault();
  renderNobelYear(Number(nobelYear.value));
});
nobelYear.addEventListener("change", () => {
  renderNobelYear(Number(nobelYear.value));
});
nobelPrev.addEventListener("click", () => {
  shiftNobelYear(-1);
});
nobelNext.addEventListener("click", () => {
  shiftNobelYear(1);
});
