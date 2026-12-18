-- HealthGrid AI — facility data model
-- PostgreSQL 15+. Syntactic only: no app wiring yet.
--
-- Design intent
--   1. One facility table, read by the list, the map AND the assistant. No component has
--      its own copy of a facility.
--   2. Every facility carries its own provenance and a "last verified" date, so staleness
--      is visible rather than assumed.
--   3. Services are a controlled vocabulary, not free text, because the patient filter and
--      the assistant both depend on them matching exactly.
--   4. Nothing here identifies a patient. Reports are anonymous by default.

CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- ------------------------------------------------------------------ geography
CREATE TABLE IF NOT EXISTS lga (
    id          serial PRIMARY KEY,
    state       text NOT NULL,
    name        text NOT NULL,
    UNIQUE (state, name)
);

CREATE TABLE IF NOT EXISTS ward (
    id          serial PRIMARY KEY,
    lga_id      integer NOT NULL REFERENCES lga(id) ON DELETE RESTRICT,
    name        text NOT NULL,          -- "Ward 07", "Jimeta Ward"
    UNIQUE (lga_id, name)
);

-- ------------------------------------------------------------------ vocabulary
CREATE TABLE IF NOT EXISTS service (
    code        text PRIMARY KEY,        -- 'immunisation', 'antenatal', 'delivery'
    label_en    text NOT NULL,
    label_ff    text,                    -- Fulfulde; NULL means "not yet translated"
    label_ha    text,                    -- Hausa
    icon        text,                    -- icon key used by the interface
    sort_order  integer NOT NULL DEFAULT 0
);

-- ------------------------------------------------------------------ facility
CREATE TYPE facility_kind AS ENUM (
    'phc', 'health_post', 'maternity', 'general_hospital', 'private_clinic', 'pharmacy', 'chemist'
);
CREATE TYPE facility_owner AS ENUM ('government', 'private', 'faith_based', 'ngo', 'unknown');
CREATE TYPE facility_status AS ENUM ('active', 'temporarily_closed', 'closed', 'unknown');
CREATE TYPE fee_policy AS ENUM ('free', 'subsidised', 'fee_for_service', 'unknown');
-- Who confirmed this record, in ascending order of trust.
CREATE TYPE verification_state AS ENUM (
    'unverified', 'community_verified', 'staff_verified', 'official_source'
);

CREATE TABLE IF NOT EXISTS facility (
    id                  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    name                text NOT NULL,
    name_local          text,                      -- Fulfulde / common local name
    kind                facility_kind NOT NULL,
    ownership           facility_owner NOT NULL DEFAULT 'unknown',
    ward_id             integer REFERENCES ward(id) ON DELETE SET NULL,
    lga_id              integer NOT NULL REFERENCES lga(id) ON DELETE RESTRICT,

    address             text,
    landmark            text,                      -- what people actually navigate by
    lat                 double precision NOT NULL CHECK (lat BETWEEN 4 AND 14),
    lng                 double precision NOT NULL CHECK (lng BETWEEN 2.5 AND 15),

    phone_primary       text,
    phone_alternate     text,
    -- NULL = we do not know. Do not default to false: GRID3 does not carry opening hours,
    -- and asserting "not 24 hours" for a facility we never checked is a lie the UI would repeat.
    is_24_hours         boolean,
    fee_policy          fee_policy NOT NULL DEFAULT 'unknown',
    status              facility_status NOT NULL DEFAULT 'unknown',
    notes               text,

    -- trust layer: never null-able in practice, enforced by the trigger below
    verification_state  verification_state NOT NULL DEFAULT 'unverified',
    last_verified_at    timestamptz,
    verified_by         text,                      -- staff name or source name

    created_at          timestamptz NOT NULL DEFAULT now(),
    updated_at          timestamptz NOT NULL DEFAULT now()
);

-- "Near me" is the hottest query in the product: no PostGIS needed at this scale.
CREATE INDEX IF NOT EXISTS ix_facility_lat_lng ON facility (lat, lng);
CREATE INDEX IF NOT EXISTS ix_facility_lga ON facility (lga_id);
CREATE INDEX IF NOT EXISTS ix_facility_verified ON facility (last_verified_at DESC NULLS LAST);
CREATE INDEX IF NOT EXISTS ix_facility_status ON facility (status);
CREATE UNIQUE INDEX IF NOT EXISTS ux_facility_name_ward ON facility (lower(name), ward_id);

-- ------------------------------------------------------------------ services offered
CREATE TYPE service_availability AS ENUM ('available', 'sometimes', 'not_available', 'unverified');

CREATE TABLE IF NOT EXISTS facility_service (
    facility_id     uuid NOT NULL REFERENCES facility(id) ON DELETE CASCADE,
    service_code    text NOT NULL REFERENCES service(code) ON DELETE RESTRICT,
    availability    service_availability NOT NULL DEFAULT 'unverified',
    note            text,                          -- "Tuesdays and Thursdays only"
    last_verified_at timestamptz,
    PRIMARY KEY (facility_id, service_code)
);

CREATE INDEX IF NOT EXISTS ix_facility_service_code ON facility_service (service_code, availability);

-- ------------------------------------------------------------------ opening hours
CREATE TABLE IF NOT EXISTS opening_hours (
    facility_id  uuid NOT NULL REFERENCES facility(id) ON DELETE CASCADE,
    day_of_week  smallint NOT NULL CHECK (day_of_week BETWEEN 0 AND 6),  -- 0 = Sunday
    opens_at     time,
    closes_at    time,
    is_closed    boolean NOT NULL DEFAULT false,
    CHECK (is_closed OR (opens_at IS NOT NULL AND closes_at IS NOT NULL AND closes_at > opens_at))
);

CREATE UNIQUE INDEX IF NOT EXISTS ux_opening_hours ON opening_hours (facility_id, day_of_week);

-- Public holidays, strikes, closures: overrides the weekly pattern for one date.
CREATE TABLE IF NOT EXISTS hours_exception (
    facility_id  uuid NOT NULL REFERENCES facility(id) ON DELETE CASCADE,
    on_date      date NOT NULL,
    is_closed    boolean NOT NULL,
    opens_at     time,
    closes_at    time,
    reason       text,
    PRIMARY KEY (facility_id, on_date)
);

-- ------------------------------------------------------------------ provenance
CREATE TABLE IF NOT EXISTS facility_source (
    id           serial PRIMARY KEY,
    facility_id  uuid NOT NULL REFERENCES facility(id) ON DELETE CASCADE,
    source_name  text NOT NULL,          -- "PHC list, Adamawa SPHCDA", "GRID3", "field visit"
    source_url   text,
    licence      text,
    retrieved_at timestamptz NOT NULL DEFAULT now()
);

-- Append-only: how a record earned its current verification_state.
CREATE TABLE IF NOT EXISTS verification_event (
    id           bigserial PRIMARY KEY,
    facility_id  uuid NOT NULL REFERENCES facility(id) ON DELETE CASCADE,
    from_state   verification_state,
    to_state     verification_state NOT NULL,
    method       text NOT NULL,          -- 'phone_call' | 'field_visit' | 'official_list' | 'community'
    source_ref   text,                   -- required when to_state = 'official_source'
    actor        text NOT NULL,
    note         text,
    at           timestamptz NOT NULL DEFAULT now()
);

-- ------------------------------------------------------------------ corrections from the public
CREATE TYPE report_kind AS ENUM (
    'wrong_location', 'closed', 'wrong_phone', 'service_missing', 'wrong_hours', 'other'
);
CREATE TYPE report_status AS ENUM ('open', 'accepted', 'rejected');

CREATE TABLE IF NOT EXISTS correction_report (
    id            bigserial PRIMARY KEY,
    facility_id   uuid NOT NULL REFERENCES facility(id) ON DELETE CASCADE,
    kind          report_kind NOT NULL,
    message       text,
    -- Optional and never required: the product must work without collecting a phone number.
    reporter_contact text,
    status        report_status NOT NULL DEFAULT 'open',
    created_at    timestamptz NOT NULL DEFAULT now(),
    handled_at    timestamptz,
    handled_by    text
);

CREATE INDEX IF NOT EXISTS ix_report_open ON correction_report (facility_id, status);

-- ------------------------------------------------------------------ rules the app relies on
-- A record cannot claim to be verified without saying when and by whom.
-- `last_verified_at` is written by the server together with the state, so the first
-- verification of a never-verified facility (last_verified_at IS NULL) is an ordinary
-- UPDATE, not an exception: the guard is satisfied in the same statement.
CREATE OR REPLACE FUNCTION facility_verification_guard() RETURNS trigger AS $$
BEGIN
    IF NEW.verification_state <> 'unverified' AND NEW.last_verified_at IS NULL THEN
        RAISE EXCEPTION 'verification_state % requires last_verified_at', NEW.verification_state;
    END IF;
    NEW.updated_at := now();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_facility_verification ON facility;
CREATE TRIGGER trg_facility_verification
    BEFORE INSERT OR UPDATE ON facility
    FOR EACH ROW EXECUTE FUNCTION facility_verification_guard();

-- An official_source claim must name the document it came from, and no event may
-- claim a verified state without a method. Evidence, not intent.
CREATE OR REPLACE FUNCTION verification_event_guard() RETURNS trigger AS $$
BEGIN
    IF NEW.to_state = 'official_source' AND NEW.source_ref IS NULL THEN
        RAISE EXCEPTION 'official_source requires source_ref';
    END IF;
    IF NEW.to_state <> 'unverified' AND (NEW.method IS NULL OR NEW.actor IS NULL) THEN
        RAISE EXCEPTION 'verification event requires method and actor';
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_verification_event_guard ON verification_event;
CREATE TRIGGER trg_verification_event_guard
    BEFORE INSERT ON verification_event
    FOR EACH ROW EXECUTE FUNCTION verification_event_guard();

-- ------------------------------------------------------------------ read views
-- What the patient list, the map and the assistant all query. One definition, three clients.
CREATE OR REPLACE VIEW facility_public AS
SELECT
    f.id,
    f.name,
    f.name_local,
    f.kind,
    f.ownership,
    f.lat,
    f.lng,
    f.phone_primary,
    f.is_24_hours,
    f.fee_policy,
    f.status,
    f.verification_state,
    f.last_verified_at,
    w.name  AS ward,
    l.name  AS lga,
    l.state,
    -- Staleness is computed, never stored: 180 days is the re-verification threshold.
    (f.last_verified_at IS NULL OR f.last_verified_at < now() - interval '180 days') AS needs_reverification,
    COALESCE(
        (SELECT array_agg(fs.service_code ORDER BY s.sort_order)
           FROM facility_service fs
           JOIN service s ON s.code = fs.service_code
          WHERE fs.facility_id = f.id AND fs.availability IN ('available', 'sometimes')),
        ARRAY[]::text[]
    ) AS services
FROM facility f
LEFT JOIN ward w ON w.id = f.ward_id
JOIN lga l ON l.id = f.lga_id
WHERE f.status <> 'closed';

-- ------------------------------------------------------------------ seed: the service list
INSERT INTO service (code, label_en, label_ff, label_ha, icon, sort_order) VALUES
  ('immunisation', 'Immunisation',       NULL, NULL, 'syringe',    10),
  ('antenatal',    'Antenatal care',     NULL, NULL, 'heart',      20),
  ('delivery',     'Delivery / maternity', NULL, NULL, 'mother',   30),
  ('malaria',      'Malaria treatment',  NULL, NULL, 'mosquito',   40),
  ('family_planning', 'Family planning', NULL, NULL, 'family',    50),
  ('nutrition',    'Nutrition',          NULL, NULL, 'bowl',       60),
  ('tb_hiv',       'TB / HIV services',  NULL, NULL, 'ribbon',     70),
  ('pharmacy',     'Pharmacy / medicines', NULL, NULL, 'pill',     80),
  ('lab',          'Laboratory tests',   NULL, NULL, 'flask',      90)
ON CONFLICT (code) DO NOTHING;
-- label_ff is deliberately left NULL: Fulfulde strings must come from a native speaker,
-- not from a translation tool. Anything NULL is hidden from the Fulfulde interface and
-- flagged in the untranslated report rather than shown as English.
