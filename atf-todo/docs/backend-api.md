# ATF To-Do API — Backend Integration Notes

## 1. Overview

This document describes the existing backend API for frontend integration and testing.

- API framework: FastAPI
- Current database: SQLite
- API version prefix: `/api/v1`
- Authentication: server-side sessions using an HTTP-only cookie
- Session cookie name: `hg_session`
- Session lifetime: 7 days

All private list and task endpoints require an authenticated session.

## 2. Authentication

### Register

`POST /api/v1/auth/register`

Request fields: `email`, `password`.

Success: `201 Created`. Returns the user `id` and `email`, and sets the session cookie.

### Login

`POST /api/v1/auth/login`

Uses the same request and response structure as registration. Success: `200 OK`. Sets the session cookie.

### Current user

`GET /api/v1/auth/me`

Requires authentication. Returns the authenticated user `id` and `email`.

### Logout

`POST /api/v1/auth/logout`

Success: `204 No Content`. Deletes the supplied server-side session when present and clears the session cookie.

### Authentication errors

- `401 not_signed_in`: no session cookie was supplied.
- `401 session_expired`: the session is missing or expired.
- `401 invalid_credentials`: email or password is incorrect.
- `409 email_taken`: email is already registered.
- `422`: request validation failed.

Passwords require at least 8 characters. Emails are normalized to lowercase and validated.

## 3. Lists API

All list endpoints require authentication and operate only on the signed-in user records.

### List endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/v1/lists` | Get the current user lists |
| POST | `/api/v1/lists` | Create a list |
| GET | `/api/v1/lists/{list_id}` | Get one list |
| PATCH | `/api/v1/lists/{list_id}` | Rename a list |
| DELETE | `/api/v1/lists/{list_id}` | Delete a list |

### Create a list

`POST /api/v1/lists`

Request:

`{"name": "Work"}`

Success: `201 Created`.

### List response

Each list contains:

- `id`: list identifier.
- `name`: list name.
- `taskCount`: total number of tasks.
- `openCount`: number of incomplete tasks.

The list collection response uses an `items` array.

### Rename a list

`PATCH /api/v1/lists/{list_id}`

Request: `{"name": "Updated name"}`.

### Delete a list

`DELETE /api/v1/lists/{list_id}`

Success: `204 No Content`. Deleting a list also deletes its tasks.

List names are trimmed and whitespace is normalized. Empty names are rejected; maximum length is 60 characters. A missing or non-owned list returns `404 list_not_found`.

## 4. Tasks API

All task endpoints require authentication. Users can access tasks only through lists they own.

### Task endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/v1/lists/{list_id}/tasks` | Get tasks in a list |
| POST | `/api/v1/lists/{list_id}/tasks` | Create a task |
| PATCH | `/api/v1/tasks/{task_id}` | Edit, complete, or reopen a task |
| DELETE | `/api/v1/tasks/{task_id}` | Delete a task |

### Create a task

`POST /api/v1/lists/{list_id}/tasks`

Request: `{"title": "Prepare report"}`.

Success: `201 Created`.

### Task response fields

- `id`: task identifier.
- `listId`: owning list identifier.
- `title`: task title.
- `completed`: completion status.
- `createdAt`: creation timestamp.
- `updatedAt`: last update timestamp.

### Filter tasks

`GET /api/v1/lists/{list_id}/tasks?filter=all`

Supported filters: `all`, `active`, `completed`. The default is `all`; pass the selected value using the `filter` query parameter.

The response contains `items` and `counts`.

### Update a task

`PATCH /api/v1/tasks/{task_id}`

Accepts `title`, `completed`, or both. Example: `{"completed": true}` completes a task; `{"completed": false}` reopens it.

An empty update is rejected with `422 nothing_to_update`.

### Delete a task

`DELETE /api/v1/tasks/{task_id}`

Success: `204 No Content`.

Task titles are trimmed and whitespace is normalized. Empty titles are rejected; maximum length is 120 characters. Invalid filters return `422 invalid_filter`. Missing or non-owned tasks and lists return 404.

## 5. Database schema

The current backend uses SQLite. The database file is `api/tasks.db` and must remain untracked.

### Tables

**user**
- `id`: integer primary key.
- `email`: unique, case-insensitive email.
- `password_hash`: securely hashed password.
- `created_at`: creation timestamp.

**session**
- `token`: primary key.
- `user_id`: references `user.id`.
- `created_at`: session creation timestamp.
- `expires_at`: session expiration timestamp.

**list**
- `id`: integer primary key.
- `user_id`: references `user.id`.
- `name`: list name.
- `created_at`, `updated_at`: timestamps.

**task**
- `id`: integer primary key.
- `list_id`: references `list.id`.
- `title`: task title.
- `completed`: integer boolean, default 0.
- `created_at`, `updated_at`: timestamps.

Foreign-key enforcement is enabled. Deleting a user cascades to their sessions and lists; deleting a list cascades to its tasks.

## 6. Security and ownership

### Password handling

- Passwords are never stored as plaintext.
- Password hashes use PBKDF2-HMAC-SHA256 with 240,000 iterations and a random salt.
- Password verification uses constant-time comparison.

### Session handling

- Session tokens are generated using a cryptographically secure random generator.
- Sessions expire after 7 days.
- The `hg_session` cookie is HTTP-only, uses `SameSite=Lax`, and has path `/`.
- `COOKIE_SECURE=true` enables the Secure cookie flag for HTTPS deployments. The local default is false.

### User data isolation

- Private endpoints require a valid session.
- List queries and mutations are scoped to the authenticated user.
- Task access is checked through ownership of the parent list.
- Cross-user access is rejected using the same not-found response as missing records.
- Repository update and delete operations also enforce ownership.

Never commit `.env`, database files, passwords, session tokens, or other secrets.

## 7. Frontend integration guidance

### Authentication

- Use the registration and login endpoints to establish a session.
- Keep the session cookie managed by the browser; do not store session tokens in local storage.
- Send requests with credentials enabled when the frontend and API use different origins.
- Use `GET /api/v1/auth/me` to restore the current signed-in user state.
- Use `POST /api/v1/auth/logout` when signing out.

### Lists and tasks

- Load the signed-in user lists from `GET /api/v1/lists`.
- Use the returned list `id` when requesting or creating tasks.
- Refresh list and task data after successful mutations, or update the UI from the returned response.
- Use the task `completed` field to represent completion state.
- Use `all`, `active`, and `completed` for task filters.

### Error handling

- Treat HTTP status codes as the primary success or failure indicator.
- Validation and application errors use the `detail.error` structure with `code` and `message` fields.
- A `401` response means the user must authenticate again.
- A `404` response can mean the record does not exist or does not belong to the current user.
- A `422` response indicates invalid input or an invalid operation.

The backend remains responsible for validation, authentication, and record ownership. Frontend checks are not a substitute for server-side enforcement.

## 8. Backend test evidence

The backend test suite was run from the `api` directory using:

`python -m pytest -q`

Latest recorded result: **31 passed**.

Coverage includes:

- User registration, login, logout, and session validation.
- Password hashing and cookie security settings.
- Invalid credentials, duplicate email, and weak-password validation.
- List creation, retrieval, renaming, and deletion.
- Task creation, editing, completion, reopening, deletion, and filtering.
- Task and list counts.
- Cross-user data isolation and rejection of unauthorized access.
- Repository-level ownership checks for task updates and deletes.

Warnings were reported by the installed FastAPI/Starlette stack under Python 3.14. The test run completed successfully; warnings were not test failures.

## 9. Integration notes

- API base path: `/api/v1`.
- Current persistence implementation: SQLite.
- Database file: `api/tasks.db` (ignored by Git).
- Session duration: 7 days.
- Production deployments must use HTTPS and set `COOKIE_SECURE=true`.
- Coordinate API contract changes with the backend engineer before changing frontend assumptions.
