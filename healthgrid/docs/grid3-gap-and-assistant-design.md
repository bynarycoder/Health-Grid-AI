# Two things elaborated

What "GRID3 alone" actually gives us, and how the assistant survives with no approved AI provider.

---

# 1. The GRID3 gap, field by field

GRID3 NGA Health Facilities v4.0 is a point layer. It is excellent at *where*, and empty at *what you can get there*. Mapping to our schema:

| Our column | GRID3 source | Result |
|---|---|---|
| `name` | facility name | ✅ populated |
| `kind` | facility type | ✅ populated, via a mapping table (GRID3's type vocabulary → our 7-value enum) |
| `ownership` | ownership | ✅ populated, same mapping approach |
| `ward`, `lga`, `state` | ward / LGA / state attributes | ✅ populated — but ward names must be matched to our `ward` table, or the planner filters break |
| `lat`, `lng` | coordinates | ✅ populated — after dropping records with no coordinates (≈11,700 nationally in v4.0) |
| `name_local` (Fulfulde) | — | ❌ null |
| `address`, `landmark` | — | ❌ null |
| `phone_primary`, `phone_alternate` | — | ❌ null |
| `is_24_hours` | — | ❌ **unknown** (see below) |
| `fee_policy` | — | ❌ `unknown` |
| `status` (open/closed) | — | ❌ `unknown` |
| `opening_hours` table | — | ❌ empty |
| `facility_service` table | — | ❌ empty |
| `verification_state` | — | ❌ `unverified` — GRID3 calls itself "non-exhaustive, non-validated" |
| `facility_source` | — | ✅ "GRID3 v4.0, CC BY 4.0, retrieved <date>" |

**Consequence for the pilot:** the screens can honestly show name, type, ownership, ward, distance, directions — and must show *"not recorded"* everywhere else. That is a much thinner product than the four-component pitch implies.

**Consequence for the proposal:** promise what GRID3 can populate. Then say plainly that services, hours, contacts and verification are the layer the Partner's data unlocks. That single sentence does two things — it stops us over-promising, and it explains why the Partner's dataset is central rather than decorative.

**One schema fix this forced.** `is_24_hours` was `NOT NULL DEFAULT false`, which would assert "this clinic is not open 24 hours" for a facility nobody ever checked. It is now nullable: `NULL` means unknown, and the interface says so. Same reasoning applies to any future boolean we can't source.

---

# 2. The assistant with no approved AI provider

The compliance question ("which LLM is approved?") can be made irrelevant to delivery, because an LLM is not needed to answer *"where is the nearest clinic that does X?"* — that is a database query plus a sentence template.

## The provider ladder

```
              ┌─────────────────────────────┐
question ───▶ │  retrieval (always)         │  SQL over facility_public
              └──────────────┬──────────────┘
                             ▼
              ┌─────────────────────────────┐
              │  provider (config-selected) │
              └──┬────────┬────────┬────────┘
                 │        │        │
        template │  gemini│  groq  │  (future: approved local model)
                 ▼        ▼        ▼
              one sentence + facility ids + verification dates
```

- **`template`** (default): deterministic slot-filling from the retrieved record —
  *"Nearest immunisation: Jimeta Model PHC, 1.2 km, open until 5 pm."* No network call, no data leaves the server, no provider approval needed.
- **`gemini` / `groq`**: same retrieval, model only rephrases and handles messier questions. Enabled by an env var once ATF approves.
- **`local`**: an offline model, if ATF's answer is "no third-party providers".

All four implement one interface:

```python
class AnswerProvider(Protocol):
    name: str
    def answer(self, question: str, facilities: list[dict], lang: str) -> Answer: ...
```

So ATF's decision becomes `LLM_PROVIDER=groq` in an environment file — not a rewrite, not a re-architecture, and not a reason to stop building this week.

## What this buys beyond compliance

- **The demo cannot fail because of a network call or an unapproved provider.** The template path is the fallback and the default.
- **Every answer is traceable.** The retrieval result is the answer; the model never invents a facility.
- **Evaluation is trivial.** Ten scripted questions, run against each provider, compared against the expected facility id. That table is evidence for the submission.

## The honest limit

A template answers *"nearest immunisation centre"* well. It answers *"my child has a fever and the clinic is closed, what do I do?"* badly — that is a medical-advice question, and the correct behaviour is to refuse and show the nearest open facility. Saying that in the proposal scores better than pretending the assistant is a doctor.

---

# 3. Build order, unchanged by the compliance question

1. `scripts/ingest_grid3.py` — reads a path or URL from an environment variable, never from the repo; drops coordinate-less rows; maps type and ownership; writes `facility_source` rows; idempotent upsert by GRID3 global id.
2. `GET /api/v1/facilities` — the contract in `facility-schema.md`, with "unknown" fields returned as `null`, never as a default.
3. List and detail screens against that API, using a seeded synthetic fixture that mirrors the same shape.
4. Map view (Leaflet + OSM tiles, attribution on the map).
5. Assistant behind the provider interface, template provider first.
6. Attribution file: GRID3 (CC BY 4.0), OpenStreetMap (ODbL 1.0) — both required, both in the repo, no data.

Nothing in that list touches Partner data, and nothing in it changes if ATF approves a provider tomorrow.
