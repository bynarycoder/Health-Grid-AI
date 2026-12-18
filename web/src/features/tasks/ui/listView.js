// One list: add, edit, complete, delete tasks. Counts come from the API, not from counting the DOM.
import { h, mount } from "../../../shared/lib/dom.js";
import { listApi } from "../../../entities/list/api.js";
import { createTaskStore } from "../model/taskStore.js";

export function renderListView({ listId, navigate }) {
  const store = createTaskStore(listId);
  let listName = "List";

  listApi.get(listId).then((l) => { listName = l.name; titleEl.textContent = l.name; })
    .catch(() => navigate("#/"));

  const titleEl = h("h1", {}, "…");
  const countsEl = h("p", { class: "sub" }, "");
  const errorEl = h("p", { class: "error", hidden: true, role: "alert" });
  const listEl = h("ul", { class: "tasks" });
  const filtersEl = h("nav", { class: "filters", "aria-label": "Filter tasks" });

  const input = h("input", { type: "text", maxlength: "120", required: true,
                             placeholder: "Add a task", "aria-label": "New task" });
  const form = h("form", {
    class: "row",
    onsubmit: async (e) => {
      e.preventDefault();
      const title = input.value.trim();
      if (!title) return;
      input.value = "";
      await store.add(title);
    },
  }, [input, h("button", { class: "primary", type: "submit" }, "Add")]);

  store.subscribe(({ items, counts, filter, status, error }) => {
    countsEl.textContent = `${counts.open} outstanding of ${counts.all}`;
    errorEl.hidden = !error;
    errorEl.textContent = error ?? "";

    filtersEl.replaceChildren(...["all", "active", "completed"].map((key) =>
      h("button", {
        type: "button",
        class: key === filter ? "is-active" : "",
        onclick: () => store.setFilter(key),
      }, key === "all" ? "All" : key === "active" ? "Outstanding" : "Done")));

    if (status === "loading" && items.length === 0) {
      listEl.replaceChildren(h("li", { class: "muted" }, "Loading tasks…"));
      return;
    }
    if (items.length === 0) {
      listEl.replaceChildren(h("li", { class: "empty" },
        filter === "all" ? "No tasks in this list yet." : "Nothing matches this filter."));
      return;
    }

    listEl.replaceChildren(...items.map((task) => {
      const box = h("input", { type: "checkbox", "aria-label": `Mark "${task.title}" ${task.completed ? "outstanding" : "done"}` });
      box.checked = task.completed;
      box.addEventListener("change", () => store.toggle(task));

      return h("li", { class: task.completed ? "task is-done" : "task" }, [
        box,
        h("span", { class: "title" }, task.title),
        h("button", {
          class: "ghost small", type: "button",
          onclick: async () => {
            const next = prompt("Edit task:", task.title);
            if (next && next.trim() && next.trim() !== task.title) await store.rename(task, next.trim());
          },
        }, "Edit"),
        h("button", {
          class: "ghost small danger", type: "button",
          "aria-label": `Delete "${task.title}"`,
          onclick: () => store.remove(task),
        }, "Delete"),
      ]);
    }));
  });

  mount(
    h("header", { class: "head" }, [
      h("div", {}, [
        h("button", { class: "link", type: "button", onclick: () => navigate("#/") }, "← All lists"),
        titleEl,
        countsEl,
      ]),
    ]),
    form,
    filtersEl,
    errorEl,
    listEl,
  );

  store.load();
}
