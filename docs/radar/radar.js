"use strict";

const plot = document.querySelector("#plot");
const list = document.querySelector("#entries");
const count = document.querySelector("#count");
const filters = [...document.querySelectorAll(".filters select")];

// Angles start at the positive x-axis and increase clockwise.
const quadrantStart = { execution: 180, orchestration: 270, verification: 0, observability: 90 };
const radius = { adopt: 9, trial: 19, assess: 32, hold: 44 };
const markerCapacity = { adopt: 1, trial: 2, assess: 4, hold: 5 };

function element(tag, content, className) {
  const node = document.createElement(tag);
  node.textContent = content;
  if (className) node.className = className;
  return node;
}

function filterLabel(id, value) {
  return document.getElementById(id).querySelector(`option[value="${value}"]`).textContent;
}

const items = radarCatalog.map((entry, index) => {
  const marker = element("a", String(index + 1), `dot ${entry.type}`);
  marker.href = `#${entry.id}`;

  const card = document.createElement("article");
  card.id = entry.id;
  const status = ["area", "ring", "type"].map(id => filterLabel(id, entry[id])).join(" · ");
  marker.setAttribute("aria-label", `${entry.title} · ${status}`);
  const report = element("a", "打开研究与证据");
  report.href = entry.report;
  card.append(
    element("h3", `${index + 1}. ${entry.title}`),
    element("p", status, "status"),
    element("p", entry.scope),
    element("p", entry.evidence),
    element("p", entry.next, "note"),
    report
  );
  list.append(card);
  return { entry, marker, card };
});

function position(marker, area, ring, fraction) {
  const angle = (quadrantStart[area] + 90 * fraction) * Math.PI / 180;
  marker.style.left = `${50 + radius[ring] * Math.cos(angle)}%`;
  marker.style.top = `${50 + radius[ring] * Math.sin(angle)}%`;
}

function updateFilters() {
  let visibleCount = 0;
  const groups = new Map();
  for (const { entry, marker, card } of items) {
    const visible = filters.every(filter => !filter.value || filter.value === entry[filter.id]);
    card.hidden = !visible;
    if (!visible) continue;
    visibleCount++;
    const key = `${entry.area}/${entry.ring}`;
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(marker);
  }

  plot.replaceChildren();
  for (const [key, markers] of groups) {
    const [area, ring] = key.split("/");
    if (markers.length > markerCapacity[ring]) {
      const group = element("a", `+${markers.length}`, "dot group");
      group.href = "#list-title";
      group.setAttribute("aria-label", `查看${filterLabel("area", area)}中${filterLabel("ring", ring)}的 ${markers.length} 个条目`);
      group.addEventListener("click", () => {
        document.getElementById("area").value = area;
        document.getElementById("ring").value = ring;
        updateFilters();
      });
      position(group, area, ring, 0.5);
      plot.append(group);
      continue;
    }
    markers.forEach((marker, index) => {
      position(marker, area, ring, (index + 1) / (markers.length + 1));
      plot.append(marker);
    });
  }
  count.textContent = visibleCount ? `显示 ${visibleCount} 项，共 ${items.length} 项` : "当前筛选没有匹配的条目。";
}

for (const filter of filters) filter.addEventListener("change", updateFilters);
updateFilters();
