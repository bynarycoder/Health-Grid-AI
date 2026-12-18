> This project lives in `atf-todo/` in a two-project repository. The other one, `healthgrid/`, is the facility platform.

# ATF Warm-Up: To-Do List Web Application

Status: **running, with authentication, per-user lists and 25 passing tests.** What is in front of you is the application, not a mockup.

---

## 1. Recommended stack

| Layer | Choice | Reason |
|---|---|---|
| Frontend | HTML, CSS and ES modules, served by the API | No build step, no toolchain to agree, works on any phone. Moves to React later without changing the structure |
| Backend | Python 3.12, FastAPI | Typed, small, fast to change, and the whole team can read it |
| Database | SQLite now, PostgreSQL for deployment | Identical SQL. SQLite means nobody waits for a database on day one; Postgres is a connection string, not a rewrite |
| Passwords | `pbkdf2_sha256`, 240,000 iterations, per-user salt (Python standard library) | No dependency to install, and it is what `passlib` recommends for a project this size |
| Sessions | Random 256-bit token in an `HttpOnly`, `SameSite=Lax` cookie, stored server-side | Survives a page refresh, cannot be read by JavaScript, and revoking a session is one row deleted |
| Hosting | Render for the API, HTTPS by default | Free tier, and the same platform the team already deploys on |
| Tests | pytest, 25 tests, HTTP-level | Yusuf can extend them without reading Python internals |

Trade-off stated plainly: SQLite on a free host resets when the instance restarts. Before the final submission we either attach a disk or move to Postgres. That is a configuration task, not a code change.

## 2. Folder structure

```
todo-app/
  api/
    app/core/                 config, database, security, auth dependency
    app/features/auth/        register, login, logout, me
    app/features/lists/       lists owned by a user
    app/features/tasks/       tasks inside a list
    app/tests/                auth, lists, tasks, isolation
  web/
    index.html                one page shell
    styles.css                mobile-first
    src/shared/               http wrapper, config, dom helper
    src/entities/{user,list,task}/api.js
    src/features/auth/        session state + sign-in screen
    src/features/lists/       dashboard state + view
    src/features/tasks/       list state + view
```

Rule: a router parses and serialises, a service holds the rules, a repository holds the SQL. No feature imports another feature. One person per file at a time.

## 3. Run it

```bash
cd api
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000      # open http://localhost:8000
pytest -q                                       # 25 passed
```

Reset the database at any time with `rm api/tasks.db`; it is recreated on start. `tasks.db` and `.env` are gitignored.

## 4. API contract

Base `/api/v1`. JSON, camelCase, one error shape:

```json
{ "detail": { "error": { "code": "...", "message": "..." } } }
```

| Method | Path | Auth | Result |
|---|---|---|---|
| `POST` | `/auth/register` | no | `201`, sets cookie. `409 email_taken`, `422 invalid_email`, `422 weak_password` |
| `POST` | `/auth/login` | no | `200`, sets cookie. `401 invalid_credentials` |
| `POST` | `/auth/logout` | yes | `204`, clears cookie and deletes the session row |
| `GET` | `/auth/me` | yes | the signed-in user |
| `GET` | `/lists` | yes | `{ items: [{ id, name, taskCount, openCount }] }` |
| `POST` | `/lists` | yes | `201` list. `422 name_required`, `422 name_too_long` |
| `GET` | `/lists/{id}` | yes | the list, or `404` |
| `PATCH` | `/lists/{id}` | yes | rename |
| `DELETE` | `/lists/{id}` | yes | `204`, deletes its tasks too |
| `GET` | `/lists/{id}/tasks?filter=all\|active\|completed` | yes | `{ items, counts: { all, open } }` |
| `POST` | `/lists/{id}/tasks` | yes | `201` task |
| `PATCH` | `/tasks/{id}` | yes | `{ title }` or `{ completed }` |
| `DELETE` | `/tasks/{id}` | yes | `204` |

## 5. Design direction

Swiss/functional: warm paper (`#f2efe8`), ink black, hairline rules, one oxblood accent (`#7d1d2b`), monospace for metadata and counts. Deliberate choices, made against the default "modern SaaS" look:

- **No border radius, no gradients, no shadows.** Square controls, 1.5px ink checkboxes drawn in CSS.
- **The open count is the largest element in each row**, not a coloured pill. A numeral tells you your day faster than a badge does.
- **Three different words for three different states:** `empty` (never had tasks), `all done` (cleared them), `open` (work outstanding). The old build said "all done" for a list that never had a task.
- **Skeleton rows while loading**, matching the geometry of the loaded row, so nothing jumps.
- **Errors say what happened and what to do:** "That did not save. Check your connection and try again."

## 6. Security decisions worth knowing

**Passwords are hashed, never stored.** `pbkdf2_sha256`, 240,000 iterations, unique salt per user. A test reads the database directly and asserts the plaintext password does not appear in it.

**The cookie is `HttpOnly` and `SameSite=Lax`.** JavaScript cannot read the token, so a script injected into the page cannot steal a session. `Lax` blocks cross-site form posts from carrying the cookie.

**Ownership is enforced in SQL, not in the interface.** Every list query includes `AND user_id = ?`; every task query joins through the list to the owner. Hiding a button is not access control.

**Another user's data returns 404, not 403.** A 403 would confirm that the id exists. 404 says "nothing here for you", which is both safer and simpler.

**Login failures are identical** whether the email is unknown or the password is wrong. A test asserts the two responses are byte-identical, so the API cannot be used to discover which addresses are registered.

**Every private route is covered by one test** that clears the cookie and asserts `401` across all seven routes.

## 7. ATF requirements, and where each one lives

| Requirement | Implementation | Test |
|---|---|---|
| User registration | `POST /auth/register` | `test_register_signs_the_user_in` |
| Login and logout | `POST /auth/login`, `/auth/logout` | `test_logout_ends_the_session` |
| Secure password hashing | `core/security.py` | `test_password_is_hashed_not_stored` |
| Session persistence after refresh | server-side session + cookie | verified in the browser, step 7 |
| Protect pages requiring login | `current_user` dependency on every private router | `test_signed_out_requests_are_rejected_for_every_private_route` |
| Create, rename, delete a list | `features/lists` | `test_lists.py` |
| Users only access their own lists | ownership in SQL | `test_isolation.py` (7 tests) |
| Add, edit, complete, incomplete, delete tasks | `features/tasks` | `test_tasks.py` |
| Outstanding count per list | `openCount` on every list | `test_add_and_count_tasks` |
| Clean dashboard, simple navigation | `features/lists/ui`, `features/tasks/ui` | manual, Jane |
| Works on mobile and desktop | mobile-first CSS, no horizontal overflow at 400px | checked in the browser |
| Public HTTPS deployment | Render | step to do |

## 8. Division of work

| Person | Owns | Files |
|---|---|---|
| Abdulwahab | Structure, review, deployment, integration | `web/`, `api/app/main.py`, `render.yaml` |
| Bashir | Backend: schema, endpoints, validation, sessions | `api/app/core/`, `api/app/features/` |
| Jane | Screens, copy, empty and error states, accessibility | `web/styles.css`, `web/src/features/*/ui/` |
| Yusuf | Test cases, bug reports, validation runs | `api/app/tests/`, plus his own checklist |
| Adam | Scope, priorities, final review | the README and the requirement table |

The scaffold is Bashir's to rewrite. If he changes every file in `api/` and the contract table above holds, the frontend will not notice.

## 9. Four-day plan

Day 1, today: repository, structure, running application, stack agreed. **Done.**

Day 2: Bashir implements or validates the backend against the contract; Jane reviews the three screens; Yusuf writes the test checklist and runs it. No new features.

Day 3: integration, bug fixes, deployment to Render with HTTPS. Run the full checklist against the deployed URL, not localhost.

Day 4: buffer for what day 3 uncovers, README finished, final review with Adam. Nothing new is started on day 4.

## 10. Deployment

```bash
# Render: new Web Service, root directory api/
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

Three settings before it goes live:

1. `secure=True` on the session cookie (the server is behind HTTPS in production).
2. `DATABASE_URL` pointing at Postgres, or a persistent disk for SQLite. Without this, every restart wipes the data.
3. No secrets in the repository. Nothing today needs an API key, and it should stay that way.

## 11. Known gaps

- Data resets on restart until the database is moved to Postgres or given a disk.
- No email verification, no password reset, no rate limiting on login. Fine for a warm-up; say so rather than let a reviewer find it.
- Rename and edit use the browser's `prompt()`. It works and it is honest; a nicer inline editor is the first polish item if time allows.
- Deletion asks for confirmation for lists, not for tasks. Deleting a task is recoverable by retyping it; deleting a list is not.
