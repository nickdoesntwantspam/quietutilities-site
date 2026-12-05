CREATE TABLE IF NOT EXISTS events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ts TEXT NOT NULL DEFAULT (datetime('now')),
  event TEXT NOT NULL,
  path TEXT NOT NULL,
  utm_source TEXT, utm_medium TEXT, utm_campaign TEXT,
  referrer_host TEXT,
  tier TEXT,
  pv_id TEXT,
  is_test INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_events_event_ts ON events (event, ts);
CREATE TABLE IF NOT EXISTS leads (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ts TEXT NOT NULL DEFAULT (datetime('now')),
  email TEXT NOT NULL COLLATE NOCASE,
  tier TEXT,
  utm_source TEXT, utm_medium TEXT, utm_campaign TEXT,
  referrer_host TEXT,
  is_test INTEGER NOT NULL DEFAULT 0,
  test_id TEXT NOT NULL DEFAULT 'landlord-books',
  UNIQUE(email, test_id)
);

-- Added 2026-12-05 (applied with ALTER TABLE ... ADD COLUMN):
-- events: utm_content TEXT, utm_term TEXT, via TEXT, first_visit INTEGER, source_class TEXT, is_dup INTEGER NOT NULL DEFAULT 0
-- leads:  utm_content TEXT, utm_term TEXT, via TEXT, source_class TEXT
--
-- Added 2026-12-05 later the same day (shared fake-door sink):
-- events: test_id TEXT NOT NULL DEFAULT 'landlord-books'
-- leads:  rebuilt with test_id TEXT NOT NULL DEFAULT 'landlord-books' and UNIQUE(email, test_id)
--         (the original UNIQUE(email) would have blocked the same address across two tests).
-- Index:  idx_events_test_ts ON events (test_id, event, ts)
