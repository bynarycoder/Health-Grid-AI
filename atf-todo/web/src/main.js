// Composition root: session restore, then hash routing.
import { renderAuth } from "./features/auth/ui/authView.js";
import { renderDashboard } from "./features/lists/ui/dashboardView.js";
import { renderListView } from "./features/tasks/ui/listView.js";
import { session } from "./features/auth/model/session.js";
import { mount, h } from "./shared/lib/dom.js";

const navigate = (hash) => {
  if (location.hash === hash) route();
  else location.hash = hash;
};

function route() {
  const hash = location.hash || "#/";

  if (!session.user) {
    if (hash !== "#/auth") { location.replace("#/auth"); return; }
    renderAuth({ onDone: () => navigate("#/") });
    return;
  }

  if (hash === "#/auth") { navigate("#/"); return; }

  const match = hash.match(/^#\/list\/(\d+)$/);
  if (match) {
    renderListView({ listId: Number(match[1]), navigate });
    return;
  }
  renderDashboard({ navigate });
}

window.addEventListener("hashchange", route);

(async function start() {
  mount(h("p", { class: "muted" }, "Loading…"));
  await session.restore();
  route();
})();
