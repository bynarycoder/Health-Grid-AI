// Session state: who is signed in. The cookie is HttpOnly, so the truth lives on the server.
import { userApi } from "../../../entities/user/api.js";
import { ApiError } from "../../../shared/lib/http.js";

let currentUser = null;
const listeners = new Set();
const emit = () => listeners.forEach((fn) => fn(currentUser));

export const session = {
  subscribe(fn) { listeners.add(fn); fn(currentUser); return () => listeners.delete(fn); },
  get user() { return currentUser; },

  async restore() {
    try {
      currentUser = await userApi.me();
    } catch (err) {
      if (!(err instanceof ApiError) || err.status !== 401) throw err;
      currentUser = null;
    }
    emit();
    return currentUser;
  },

  async register(email, password) {
    currentUser = await userApi.register(email, password);
    emit();
    return currentUser;
  },

  async login(email, password) {
    currentUser = await userApi.login(email, password);
    emit();
    return currentUser;
  },

  async logout() {
    await userApi.logout();
    currentUser = null;
    emit();
  },
};
