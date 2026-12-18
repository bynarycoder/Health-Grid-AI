import { http } from "../../shared/lib/http.js";

export const taskApi = {
  all: (listId, filter = "all") => http.get(`/api/v1/lists/${listId}/tasks?filter=${encodeURIComponent(filter)}`),
  create: (listId, title) => http.post(`/api/v1/lists/${listId}/tasks`, { title }),
  update: (taskId, patch) => http.patch(`/api/v1/tasks/${taskId}`, patch),
  remove: (taskId) => http.del(`/api/v1/tasks/${taskId}`),
};
