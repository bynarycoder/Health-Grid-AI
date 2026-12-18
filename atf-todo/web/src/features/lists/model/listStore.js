// Dashboard state: lists with their outstanding counts.
import { listApi } from "../../../entities/list/api.js";

export function createListStore() {
  const state = { items: [], status: "idle", error: null };
  const listeners = new Set();
  const set = (patch) => { Object.assign(state, patch); listeners.forEach((fn) => fn({ ...state })); };

  async function load() {
    set({ status: "loading", error: null });
    try {
      const { items } = await listApi.all();
      set({ items, status: "ready" });
    } catch (e) {
      set({ status: "error", error: e.message });
    }
  }

  async function run(action) {
    try { await action(); await load(); return true; }
    catch (e) { set({ error: e.message }); return false; }
  }

  return {
    subscribe(fn) { listeners.add(fn); fn({ ...state }); return () => listeners.delete(fn); },
    load,
    create: (name) => run(() => listApi.create(name)),
    rename: (id, name) => run(() => listApi.rename(id, name)),
    remove: (id) => run(() => listApi.remove(id)),
  };
}
