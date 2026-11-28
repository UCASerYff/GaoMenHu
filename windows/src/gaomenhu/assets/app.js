const token = document.querySelector('meta[name="gao-token"]').content;
const search = document.querySelector("#site-search");
const list = document.querySelector("#sites");
const statusMessage = document.querySelector("#status");
const create = document.querySelector("#create-library");
let sites = new Map();
let searchSequence = 0;

async function api(path, body = {}) {
  const response = await fetch(path, {
    method: "POST",
    headers: {"Content-Type": "application/json", "X-Gao-Token": token},
    body: JSON.stringify(body)
  });
  const result = await response.json();
  if (!response.ok || !result.ok) throw new Error(result.error || "操作没有完成。");
  return result;
}

function report(error) {
  statusMessage.textContent = error.message || "悬浮启动台未能打开。";
}

function siteRow(site) {
  const row = document.createElement("li");
  const button = document.createElement("button");
  button.type = "button";
  button.className = "site";
  button.addEventListener("click", async () => {
    try {
      const {state} = await api("/api/sites/launch", {siteID: site.id});
      await showLibrary(state);
    } catch (error) {
      report(error);
    }
  });

  const icon = document.createElement("span");
  icon.className = "icon";
  icon.style.backgroundColor = site.color || "#635ce0";
  icon.setAttribute("aria-hidden", "true");
  if (site.icon) {
    const image = document.createElement("img");
    image.src = site.icon;
    image.alt = "";
    icon.append(image);
  } else {
    icon.textContent = (site.name || "?").slice(0, 1);
  }
  const name = document.createElement("span");
  name.textContent = site.name;
  button.append(icon, name);
  row.append(button);
  return row;
}

async function showSites() {
  const sequence = ++searchSequence;
  try {
    const {sites: matches} = await api("/api/floating", {query: search.value});
    if (sequence !== searchSequence) return;
    const rows = matches.filter(id => sites.has(id)).map(id => siteRow(sites.get(id)));
    list.replaceChildren(...rows);
    statusMessage.textContent = rows.length ? "" : "没有符合条件的网站。";
  } catch (error) {
    if (sequence === searchSequence) report(error);
  }
}

async function showLibrary(state) {
  const appearance = state.library?.appearance;
  document.body.dataset.appearance = appearance === "light" || appearance === "dark" ? appearance : "system";
  create.hidden = state.access !== "uninitialized";
  search.disabled = state.access !== "ready";
  if (search.disabled) {
    list.replaceChildren();
    statusMessage.textContent = state.message || "目前无法读取网站资料。";
    return;
  }
  sites = new Map(state.library.sites.map(site => [site.id, site]));
  await showSites();
}

search.addEventListener("input", showSites);
create.addEventListener("click", async () => {
  create.disabled = true;
  try {
    await showLibrary(await api("/api/library/create"));
  } catch (error) {
    report(error);
  } finally {
    create.disabled = false;
  }
});

api("/api/launcher/state").then(showLibrary).catch(report);
