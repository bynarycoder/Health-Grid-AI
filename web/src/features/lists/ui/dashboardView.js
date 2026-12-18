// Dashboard: create, rename, delete lists. Delete asks for confirmation in the UI.
import { h, mount } from "../../../shared/lib/dom.js";
import { createListStore } from "../model/listStore.js";
import { session } from "../../auth/model/session.js";

export function renderDashboard({ navigate }) {
  const store = createListStore();

  const input = h("input", { id: "list-name", type: "text", maxlength: "60", required: true,
                             placeholder: "New list name", "aria-label": "New list name" });
  const form = h("form", {
    class: "row",
    onsubmit: async (e) => {
      e.preventDefault();
      const name = input.value.trim();
      if (!name) return;
      input.value = "";
      await store.create(name);
    },
  }, [input, h("button", { class: "primary", type: "submit" }, "Add list")]);

  const listEl = h("ul", { class: "lists" });
  const errorEl = h("p", { class: "error", hidden: true, role: "alert" });

  async function logout() {
    await session.logout();
    navigate("#/auth");
  }

  store.subscribe(({ items, status, error }) => {
    errorEl.hidden = !error;
    errorEl.textContent = error ?? "";

    if (status === "loading" && items.length === 0) {
      listEl.replaceChildren(h("li", { class: "muted" }, "Loading lists…"));
      return;
    }
    if (items.length === 0) {
      listEl.replaceChildren(h("li", { class: "empty" }, "No lists yet. Create your first one above."));
      return;
    }

    listEl.replaceChildren(...items.map((list) => {
      const nameEl = h("span", { class: "name" }, list.name);
      return h("li", { class: "list-row" }, [
        h("div", { class: "list-main" }, [
          nameEl,
          list.taskCount === 0
            ? h("span", { class: "muted small" }, "empty")
            : [
                h("span", { class: "badge", "aria-label": `${list.openCount} outstanding tasks` },
                  `${list.openCount} open`),
                h("span", { class: "muted small" }, `of ${list.taskCount}`),
              ],
        ]),
        h("div", { class: "actions" }, [
          h("button", { class: "ghost", type: "button", onclick: () => navigate(`#/list/${list.id}`) }, "Open"),
          h("button", {
            class: "ghost", type: "button",
            onclick: async () => {
              const next = prompt(`Rename "${list.name}" to:`, list.name);
              if (next && next.trim() && next.trim() !== list.name) await store.rename(list.id, next.trim());
            },
          }, "Rename"),
          h("button", {
            class: "ghost danger", type: "button",
            onclick: async () => {
              if (confirm(`Delete "${list.name}" and all its tasks? This cannot be undone.`)) {
                await store.remove(list.id);
              }
            },
          }, "Delete"),
        ]),
      ]);
    }));
  });

  mount(
    h("header", { class: "head" }, [
      h("div", {}, [
        h("h1", {}, "My lists"),
        h("p", { class: "sub", id: "who" }, session.user ? session.user.email : ""),
      ]),
      h("button", { class: "ghost", type: "button", onclick: logout }, "Sign out"),
    ]),
    form,
    errorEl,
    listEl,
  );

  store.load();
}
