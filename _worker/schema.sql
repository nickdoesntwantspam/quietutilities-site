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
  email TEXT NOT NULL UNIQUE COLLATE NOCASE,
  tier TEXT,
  utm_source TEXT, utm_medium TEXT, utm_campaign TEXT,
  referrer_host TEXT,
  is_test INTEGER NOT NULL DEFAULT 0
);
