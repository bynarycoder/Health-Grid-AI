// Dashboard: ruled table of lists. The open count is the loudest element in each row.
import { h, mount } from "../../../shared/lib/dom.js";
import { createListStore } from "../model/listStore.js";
import { session } from "../../auth/model/session.js";

const skeletonRows = (n = 3) => Array.from({ length: n }, () =>
  h("li", { class: "sk", "aria-hidden": "true" }, [h("span", { class: "a" }), h("span", { class: "b" })]));

export function renderDashboard({ navigate }) {
  const store = createListStore();

  const input = h("input", { id: "list-name", type: "text", maxlength: "60", required: true,
                             placeholder: "Name it after the work, not the day", "aria-label": "New list name" });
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

  const listEl = h("ul", { class: "lists", "aria-label": "Your lists" });
  const errorEl = h("p", { class: "error", hidden: true, role: "alert" });

  async function logout() {
    await session.logout();
    navigate("#/auth");
  }

  store.subscribe(({ items, status, error }) => {
    errorEl.hidden = !error;
    if (error) {
      errorEl.replaceChildren(
        h("strong", {}, "That did not save."),
        h("span", {}, `${error} Try again; if it happens twice, the server may be restarting.`),
      );
    }

    if (status === "loading" && items.length === 0) {
      listEl.replaceChildren(...skeletonRows(3));
      return;
    }

    // zero state: this user has never made a list
    if (status === "ready" && items.length === 0) {
      listEl.replaceChildren(
        h("li", { class: "empty" }, [
          h("strong", {}, "No lists yet. "),
          "A list is one area of work: Site visit, Follow-ups, Procurement. Start with the one you already have in your head.",
        ]),
      );
      return;
    }

    listEl.replaceChildren(...items.map((list) => {
      const isZero = list.openCount === 0;
      return h("li", { class: "list-row" }, [
        h("div", { class: "list-main" }, [
          h("span", { class: "name" }, list.name),
        ]),
        h("div", { class: "list-count" }, [
          h("div", { class: isZero ? "count-big is-zero" : "count-big count-open",
                     "aria-label": `${list.openCount} of ${list.taskCount} tasks open` }, String(list.openCount)),
          // three situations, three words: never had tasks, cleared them, work outstanding
          h("span", { class: "count-label" },
            list.taskCount === 0 ? "empty" : isZero ? "all done" : "open"),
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
                if (confirm(`Delete "${list.name}"? Its ${list.taskCount} task(s) go with it. This cannot be undone.`)) {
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
        h("h1", {}, "Lists"),
        h("p", { class: "sub" }, session.user ? session.user.email : ""),
      ]),
      h("button", { class: "link", type: "button", onclick: logout }, "Sign out"),
    ]),
    form,
    errorEl,
    listEl,
  );

  store.load();
}
