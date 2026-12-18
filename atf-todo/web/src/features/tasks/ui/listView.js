// One list: ruled rows, drawn checkboxes, distinct empty and filtered-empty copy.
import { h, mount } from "../../../shared/lib/dom.js";
import { listApi } from "../../../entities/list/api.js";
import { createTaskStore } from "../model/taskStore.js";

const skeletonTasks = (n = 4) => Array.from({ length: n }, () =>
  h("li", { class: "sk-task", "aria-hidden": "true" }, [h("span", {})]));

export function renderListView({ listId, navigate }) {
  const store = createTaskStore(listId);
  const titleEl = h("h1", {}, "…");
  const countsEl = h("p", { class: "sub" }, "");
  const errorEl = h("p", { class: "error", hidden: true, role: "alert" });
  const listEl = h("ul", { class: "tasks", "aria-label": "Tasks" });
  const filtersEl = h("nav", { class: "filters", "aria-label": "Filter tasks" });

  listApi.get(listId)
    .then((l) => { titleEl.textContent = l.name; })
    .catch(() => navigate("#/"));          // gone or not ours: back to the dashboard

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
    countsEl.textContent = counts.all === 0
      ? "No tasks yet"
      : `${counts.open} open, ${counts.all - counts.open} done`;

    errorEl.hidden = !error;
    if (error) {
      errorEl.replaceChildren(
        h("strong", {}, "That change did not save."),
        h("span", {}, `${error} Check your connection and try again.`),
      );
    }

    filtersEl.replaceChildren(...["all", "active", "completed"].map((key) =>
      h("button", {
        type: "button",
        class: key === filter ? "is-active" : "",
        "aria-pressed": key === filter ? "true" : "false",
        onclick: () => store.setFilter(key),
      }, key === "all" ? "All" : key === "active" ? "Open" : "Done")));

    if (status === "loading" && items.length === 0) {
      listEl.replaceChildren(...skeletonTasks(4));
      return;
    }

    if (items.length === 0) {
      // two different situations, two different sentences
      listEl.replaceChildren(
        h("li", { class: "empty" },
          counts.all === 0
            ? h("span", {}, [h("strong", {}, "Nothing here yet. "), "Type the first task above; Enter adds it."])
            : h("span", {}, filter === "completed"
                ? "No tasks are done in this list yet."
                : "Everything in this list is done. Switch to Done to see them.")),
      );
      return;
    }

    listEl.replaceChildren(...items.map((task) => {
      const box = h("input", { type: "checkbox", "aria-label": `Mark "${task.title}" ${task.completed ? "open" : "done"}` });
      box.checked = task.completed;
      box.addEventListener("change", () => store.toggle(task));

      return h("li", { class: task.completed ? "task is-done" : "task" }, [
        box,
        h("span", { class: "title" }, task.title),
        h("div", { class: "actions" }, [
          h("button", {
            class: "ghost", type: "button",
            onclick: async () => {
              const next = prompt("Rename this task:", task.title);
              if (next && next.trim() && next.trim() !== task.title) await store.rename(task, next.trim());
            },
          }, "Rename"),
          h("button", {
            class: "ghost danger", type: "button",
            "aria-label": `Delete "${task.title}"`,
            onclick: () => store.remove(task),
          }, "Delete"),
        ]),
      ]);
    }));
  });

  titleEl.style.marginTop = "8px";

  mount(
    h("header", { class: "head" }, [
      h("div", {}, [
        h("button", { class: "link", type: "button", onclick: () => navigate("#/") }, "Back to lists"),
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
