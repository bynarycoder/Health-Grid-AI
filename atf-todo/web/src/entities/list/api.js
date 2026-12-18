import { http } from "../../shared/lib/http.js";

export const listApi = {
  all: () => http.get("/api/v1/lists"),
  get: (id) => http.get(`/api/v1/lists/${id}`),
  create: (name) => http.post("/api/v1/lists", { name }),
  rename: (id, name) => http.patch(`/api/v1/lists/${id}`, { name }),
  remove: (id) => http.del(`/api/v1/lists/${id}`),
};
