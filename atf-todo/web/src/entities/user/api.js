import { http } from "../../shared/lib/http.js";

export const userApi = {
  me: () => http.get("/api/v1/auth/me"),
  register: (email, password) => http.post("/api/v1/auth/register", { email, password }),
  login: (email, password) => http.post("/api/v1/auth/login", { email, password }),
  logout: () => http.post("/api/v1/auth/logout"),
};
