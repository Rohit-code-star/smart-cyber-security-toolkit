-- create_scan_logs.sql
CREATE TABLE IF NOT EXISTS scan_logs (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user TEXT NOT NULL,
  scan_type TEXT NOT NULL,
  input TEXT,
  result TEXT,
  confidence REAL,
  timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- optional index to speed user queries
CREATE INDEX IF NOT EXISTS idx_scan_logs_user ON scan_logs(user);
CREATE INDEX IF NOT EXISTS idx_scan_logs_ts ON scan_logs(timestamp);
