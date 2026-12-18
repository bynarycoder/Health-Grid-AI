# Release notes

## v1.0.0, 17 December 2026: first working build

**What works**

- Register, sign in, sign out. Passwords hashed with pbkdf2_sha256, 240,000 iterations, unique salt per user.
- Sessions persist across refresh and browser restart. Server-side session rows, HttpOnly SameSite=Lax cookie.
- Lists: create, rename, delete (with confirmation), outstanding count per list.
- Tasks: add, edit, complete, reopen, delete. Filters for all, outstanding and done.
- Every list and task is scoped to its owner in SQL. A second account gets 404, not 403.
- Responsive from 320px up. No horizontal scrolling at 400px.

**Evidence**

- 25 automated tests pass, including 7 isolation tests and one that reads the database to prove the password is not stored in plain text.
- Browser walkthrough at phone width: register, two lists, three tasks, complete, filter, refresh, sign out, sign in, wrong password refused, second account sees an empty dashboard.

**Known limitations**

- SQLite on a free host resets on restart. Move to Postgres or attach a disk before submission.
- `COOKIE_SECURE` must be set to true behind HTTPS, otherwise the cookie is sent over plain HTTP too.
- No email verification, no password reset, no login rate limiting.
- Rename and edit use the browser's `prompt()`. Works everywhere, looks plain.

**Not in this release**

- Sharing a list between users, due dates, search, undo. Each needs new endpoints and tests.

**Upgrade notes for Bashir**

The backend in `api/` is a reference implementation of the contract in the README. It can be replaced file by file. The contract table is the boundary: keep it and the frontend needs no changes.
