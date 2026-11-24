let dragOffsetX = 0;
let dragOffsetY = 0;

function layoutSpeichern(zettelId, werte) {
  if (typeof fetch !== "function" || !zettelId) return;
  fetch("/api/layout/" + encodeURIComponent(zettelId), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(werte),
  }).catch((err) => console.error("Layout konnte nicht gespeichert werden:", err));
}

function layoutBatchSpeichern(eintraege) {
  if (typeof fetch !== "function" || !eintraege || Object.keys(eintraege).length === 0) return;
  fetch("/api/layout", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(eintraege),
  }).catch((err) => console.error("Layout konnte nicht gespeichert werden:", err));
}

function dragstartHandler(ev) {
  try {
    const card = ev.currentTarget;
    ev.dataTransfer.setData("zettel", card.id);
    const rect = card.getBoundingClientRect();
    dragOffsetX = ev.clientX - rect.left;
    dragOffsetY = ev.clientY - rect.top;
  } catch (error) {
    console.error(error);
  }
}

function dragoverHandler(ev) {
  ev.preventDefault();
}

function dragenterHandler(ev) {
  ev.preventDefault();
  ev.currentTarget.classList.add("is-dragover");
}

function dragleaveHandler(ev) {
  if (!ev.currentTarget.contains(ev.relatedTarget)) {
    ev.currentTarget.classList.remove("is-dragover");
  }
}

function dragendHandler() {
  document.querySelectorAll(".is-dragover").forEach((el) => {
    el.classList.remove("is-dragover");
  });
}

function dropHandler(ev) {
  ev.preventDefault();
  const target = ev.currentTarget;
  target.classList.remove("is-dragover");

  const data = ev.dataTransfer.getData("zettel");
  const element = document.getElementById(data);

  if (!element) {
    console.warn("Kein Element für ID gefunden:", data);
    return;
  }

  target.appendChild(element);

  if (target.id === "schreibtischBoard") {
    const boardRect = target.getBoundingClientRect();
    const x = Math.max(0, Math.round(ev.clientX - boardRect.left - dragOffsetX));
    const y = Math.max(0, Math.round(ev.clientY - boardRect.top - dragOffsetY));
    element.style.left = x + "px";
    element.style.top = y + "px";
    layoutSpeichern(element.id, { x, y });
  }
}

function handleSearch(e) {
  const term = e.target.value.toLowerCase().trim();
  const items = document.querySelectorAll(".zettelKarte");
  const countEl = document.getElementById("zettel-count");
  const emptyEl = document.getElementById("search-empty");
  const total = countEl ? parseInt(countEl.dataset.total, 10) : items.length;

  if (!term) {
    items.forEach((card) => card.classList.remove("is-hidden"));
    if (countEl) countEl.textContent = "Anzahl der Zettel: " + total;
    if (emptyEl) emptyEl.classList.add("is-hidden");
    return;
  }

  let treffer = 0;
  items.forEach((card) => {
    const titleEl = card.querySelector(".zettelTitel");
    const title = (titleEl ? titleEl.textContent : card.textContent).toLowerCase();

    const match = title.includes(term);
    if (match) treffer++;
    card.classList.toggle("is-hidden", !match);
  });

  if (countEl) {
    countEl.textContent = "Gefunden: " + treffer + " / " + total + " Zettel";
  }
  if (emptyEl) {
    emptyEl.classList.toggle("is-hidden", treffer > 0);
  }
}

document.addEventListener("DOMContentLoaded", () => {
  const searchBar = document.getElementById("search-bar");
  if (!searchBar) return;

  searchBar.addEventListener("input", handleSearch);

  document.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
      e.preventDefault();
      searchBar.focus();
    }
  });
});

const MIN_ZETTEL_BREITE = 120;
const MIN_ZETTEL_HOEHE = 60;

function groesse_aendern(id, deltaX = 20, deltaY = deltaX) {
  const element = document.getElementById(id);
  if (!element) return;

  const breite = Math.max(MIN_ZETTEL_BREITE, element.offsetWidth + deltaX);
  const hoehe = Math.max(MIN_ZETTEL_HOEHE, element.offsetHeight + deltaY);

  element.style.width = breite + "px";
  element.style.height = hoehe + "px";
  layoutSpeichern(id, { width: breite, height: hoehe });
}

function startResize(ev, id) {
  ev.preventDefault();
  ev.stopPropagation();

  const element = document.getElementById(id);
  if (!element) return;

  const startX = ev.clientX;
  const startY = ev.clientY;
  const startBreite = element.offsetWidth;
  const startHoehe = element.offsetHeight;
  let aktuelleBreite = startBreite;
  let aktuelleHoehe = startHoehe;
  let didDrag = false;

  element.draggable = false;

  function onMouseMove(moveEv) {
    const dx = moveEv.clientX - startX;
    const dy = moveEv.clientY - startY;
    if (Math.abs(dx) > 2 || Math.abs(dy) > 2) {
      didDrag = true;
    }
    aktuelleBreite = Math.max(MIN_ZETTEL_BREITE, startBreite + dx);
    aktuelleHoehe = Math.max(MIN_ZETTEL_HOEHE, startHoehe + dy);
    element.style.width = aktuelleBreite + "px";
    element.style.height = aktuelleHoehe + "px";
  }

  function onMouseUp(upEv) {
    document.removeEventListener("mousemove", onMouseMove);
    document.removeEventListener("mouseup", onMouseUp);
    element.draggable = true;

    if (!didDrag) {
      const schritt = upEv.shiftKey ? -20 : 20;
      groesse_aendern(id, schritt);
    } else {
      layoutSpeichern(id, { width: aktuelleBreite, height: aktuelleHoehe });
    }
  }

  document.addEventListener("mousemove", onMouseMove);
  document.addEventListener("mouseup", onMouseUp);
}

let sortAufsteigend = true;

function toggleSort() {
  const board = document.getElementById("schreibtischBoard");
  if (!board) return;

  const spalten = parseInt(board.dataset.spalten, 10) || 5;
  const abstandX = parseInt(board.dataset.abstandX, 10) || 220;
  const abstandY = parseInt(board.dataset.abstandY, 10) || 120;

  sortAufsteigend = !sortAufsteigend;

  const karten = Array.from(board.querySelectorAll(":scope > .zettelKarte"));
  karten.sort((a, b) => {
    const idA = a.dataset.id || a.id || "";
    const idB = b.dataset.id || b.id || "";
    return sortAufsteigend ? idA.localeCompare(idB) : idB.localeCompare(idA);
  });

  const batchDaten = {};
  karten.forEach((karte, nummer) => {
    const x = (nummer % spalten) * abstandX;
    const y = Math.floor(nummer / spalten) * abstandY;
    karte.style.left = x + "px";
    karte.style.top = y + "px";
    board.appendChild(karte);
    const id = karte.dataset.id || karte.id;
    if (id) {
      batchDaten[id] = { x, y };
    }
  });

  layoutBatchSpeichern(batchDaten);

  const sortBtn = document.getElementById("sortBtn");
  if (sortBtn) {
    sortBtn.textContent = sortAufsteigend ? "ID: aufsteigend ↑" : "ID: absteigend ↓";
  }
}
