# healthgrid/web

Frontend for the facility finder. Not started, on purpose: the ATF warm-up app is the active build, and the screens here need Jane's product review before anyone writes them.

The structure is the same feature-first shape as `atf-todo/web`:

```
src/
  shared/                 http wrapper, config, ui primitives
  entities/facility/       types, one API function per endpoint
  features/facility-list/  list-first screen, then the map as a second view
```

Two rules carried over from the proposal documents:

- **List first, map second.** A map assumes a capable screen, GPS permission, map reading and a megabyte of tiles. None of that can be assumed for these users.
- **"Not recorded" is a design state, not an error.** Services, hours and phone numbers are null for most GRID3 records. The interface says so plainly rather than hiding the gap.
