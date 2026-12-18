// One list's tasks: load, add, edit, toggle, delete.
import { taskApi } from "../../../entities/task/api.js";

export function createTaskStore(listId) {
  const state = { items: [], counts: { all: 0, open: 0 }, filter: "all", status: "idle", error: null };
  const listeners = new Set();
  const set = (patch) => { Object.assign(state, patch); listeners.forEach((fn) => fn({ ...state })); };

  async function load() {
    set({ status: "loading", error: null });
    try {
      const data = await taskApi.all(listId, state.filter);
      set({ items: data.items, counts: data.counts, status: "ready" });
    } catch (e) {
      set({ status: "error", error: e.message });
    }
  }

  async function run(action) {
    try { await action(); await load(); }
    catch (e) { set({ error: e.message }); }
  }

  return {
    get listId() { return listId; },
    subscribe(fn) { listeners.add(fn); fn({ ...state }); return () => listeners.delete(fn); },
    load,
    setFilter(filter) { set({ filter }); return load(); },
    add: (title) => run(() => taskApi.create(listId, title)),
    toggle: (task) => run(() => taskApi.update(task.id, { completed: !task.completed })),
    rename: (task, title) => run(() => taskApi.update(task.id, { title })),
    remove: (task) => run(() => taskApi.remove(task.id)),
  };
}
