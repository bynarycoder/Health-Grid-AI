# HealthGrid AI: API contract (v1)

One page, for the proposal. Implementation follows in the build phase.

**Base:** `https://api.healthgrid.example/api/v1` · JSON only · UTF-8 · camelCase
**Versioning:** path-versioned (`/v1`). Additive change only within v1; anything breaking becomes `/v2`.
**Auth:** anonymous read for the patient endpoints. Write endpoints (verify, review) require a bearer token. No patient identity is ever collected or stored.

---

## 1. Read endpoints

### `GET /facilities`

| Param | Type | Notes |
|---|---|---|
| `lat`, `lng` | float | Required for distance sorting. If absent, results are unordered and `distanceKm` is `null`. |
| `radiusKm` | float | Default 10, max 50 |
| `service` | string, repeatable | Values from `GET /services` |
| `type` | string, repeatable | `phc`, `health_post`, `maternity`, `general_hospital`, `private_clinic`, `pharmacy`, `chemist` |
| `openNow` | bool | Ignored for records with no opening hours; see "unknown" below |
| `verifiedOnly` | bool | Excludes `unverified` |
| `limit`, `offset` | int | Default 20 / 0, max 100 |
| `lang` | `en` \| `ff` \| `ha` | Affects labels only, never values |

```json
{
  "items": [
    {
      "id": "0f2c…",
      "name": "Jimeta Model PHC",
      "nameLocal": null,
      "type": "phc",
      "ownership": "government",
      "ward": "Ward 07",
      "lga": "Yola North",
      "state": "Adamawa",
      "distanceKm": 1.2,
      "lat": 9.2841,
      "lng": 12.4517,
      "phone": null,
      "openNow": null,
      "closesAt": null,
      "services": [],
      "feePolicy": "unknown",
      "verificationState": "unverified",
      "lastVerifiedAt": null,
      "needsReverification": true
    }
  ],
  "total": 14,
  "attribution": ["GRID3 NGA Health Facilities v4.0 (CIESIN, Columbia University, CC BY 4.0)", "© OpenStreetMap contributors (ODbL 1.0)"],
  "generatedAt": "2026-12-09T10:00:00Z"
}
```

`attribution` is returned on every list response, not only on the map, because the licence requires it wherever the data is displayed.

### `GET /facilities/{id}`

The full record: hours, services with availability, source, and the last three verification events. `404` if unknown or `closed`.

### `GET /services`

The controlled vocabulary, localised:

```json
[{ "code": "immunisation", "label": "Immunisation", "icon": "syringe", "availableFacilities": 6 }]
```

`label` returns `null` when the requested language has no confirmed translation. **The client must then show the icon and no word.** Never fall back to English.

---

## 2. Write endpoints

| Endpoint | Body | Auth | Effect |
|---|---|---|---|
| `POST /facilities/{id}/reports` | `{ "kind": "wrong_location" \| "closed" \| "wrong_phone" \| "service_missing" \| "wrong_hours" \| "other", "message": "…" }` | none | Creates an open correction report. Returns `202`. Optional contact is a separate field and is never required. |
| `POST /facilities/{id}/verify` | `{ "state": "staff_verified", "method": "phone_call", "sourceRef": "…", "note": "…" }` | reviewer | Appends a verification event and updates the record in one transaction. The server sets the timestamp and actor; the client never supplies `lastVerifiedAt`. See §2.1. |
| `PATCH /reports/{id}` | `{ "status": "accepted" \| "rejected", "resolution": "…" }` | reviewer | Closes a report; may apply a facility change through the same audit path. |

Rate limit on anonymous reports: 10 per hour per IP, silently deduplicated on identical content.

### 2.1 How a facility gets its first verification

The earlier draft rejected a verify call when `lastVerifiedAt` was null, which would have made a never-verified facility impossible to verify. Corrected rule:

- **Timestamps are server-set.** `lastVerifiedAt` and the event's `at` are assigned by the API from its own clock at the moment the call is accepted. They are derived fields: they appear in responses and are never accepted in a request body.
- **A first verification is an ordinary transition.** `unverified → community_verified | staff_verified | official_source` is the expected path for every GRID3 record, not an exception. `from_state` is read from the record; the client does not send it.
- **What is rejected** is a claim without evidence, not a record without history: a missing `method`; `official_source` without a `sourceRef`; `staff_verified` or `official_source` from a token that is not a reviewer; or a request that would move a record back to `unverified` (that needs an explicit invalidation action, which is out of scope for v1).
- **The guard lives in the database, not the handler.** A trigger rejects any row where `verification_state <> 'unverified'` and `lastVerified_at IS NULL`, so the invariant holds even if a future endpoint forgets it. Because the server writes state and timestamp together, a legitimate first verification always satisfies it.
- **Never verified still shows as needing verification.** `needsReverification` is `lastVerifiedAt IS NULL OR now() - lastVerifiedAt > 180 days`. An unverified record therefore carries the flag and the label, and is never silently treated as either verified or blocked.

```
POST /facilities/{id}/verify   { "state": "community_verified", "method": "field_visit", "note": "Confirmed open, immunisation on Tuesdays" }
→ 200  { "verificationState": "community_verified", "lastVerifiedAt": "2026-12-10T09:14:00Z", "needsReverification": false }
→ 422  { "error": { "code": "missing_method", … } }        // no evidence in the request
→ 403  { "error": { "code": "reviewer_required", … } }      // wrong token for the claimed state
```

---

## 3. The "unknown" rule

This is the part of the contract that matters most, so it is stated once and applied everywhere:

> **A field with no data is returned as `null`. It is never defaulted, inferred, or filled from a neighbouring record.**

Consequences the client must honour:

- `openNow: null` renders as **"hours not recorded"**, not as closed and not as open.
- `services: []` renders as **"services not recorded"**, not as "no services".
- `verificationState: "unverified"` is shown to the user, not hidden behind a nicer label.

A pilot on public data will return `null` for most of these. That is the intended behaviour, and the interface is designed around it.

---

## 4. Assistant endpoint

### `GET /assistant/ask?q=…&lat=…&lng=…&lang=ff`

Retrieval first; language second. The answer is composed from facility records; a language model, when approved, only rephrases.

```json
{
  "answer": "Nearest place offering immunisation: Jimeta Model PHC, 1.2 km, open until 5 pm.",
  "facilityIds": ["0f2c…"],
  "sources": [{ "facilityId": "0f2c…", "lastVerifiedAt": "2026-11-12" }],
  "notRecorded": false,
  "provider": "template",
  "lang": "en"
}
```

Rules:

1. **Only answers from `facility_public`.** No free generation, no external lookup.
2. **Returns the facility ids and their verification dates** it used.
3. **Says "not recorded"** when the record lacks the field; it does not infer.
4. **Refuses clinical questions** ("my child has a fever, what should I do?") and redirects to the nearest open facility plus a recommendation to seek a health worker.
5. `provider` names the implementation (`template`, `gemini`, `groq`, `local`), so an answer's provenance is always visible in the logs.

---

## 5. Errors

```json
{ "error": { "code": "invalid_coordinates", "message": "lat must be between 4 and 14" } }
```

| Code | Status |
|---|---|
| `invalid_coordinates` | 422 |
| `unknown_facility` | 404 |
| `unauthorised` | 401 |
| `rate_limited` | 429 |
| `service_unavailable` | 503. The assistant returns this rather than guessing |

---

## 6. What this contract deliberately does not include

- No patient records, no accounts, no profiles: there is no endpoint that could accept a name, a symptom or a phone number belonging to a user.
- No bulk export of facility data. If the Partner or a state agency needs one, it is a separate agreement, not an endpoint.
- No write path from the assistant. It answers; humans change records.
