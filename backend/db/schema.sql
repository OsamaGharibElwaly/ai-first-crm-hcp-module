CREATE TABLE IF NOT EXISTS interactions (
  id VARCHAR(64) PRIMARY KEY,
  hcp_name VARCHAR(256) NOT NULL,
  date DATE NOT NULL,
  products_discussed TEXT NOT NULL,
  notes TEXT NOT NULL,
  summary TEXT NOT NULL,
  outcome TEXT NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_interactions_hcp_name ON interactions (hcp_name);
CREATE INDEX IF NOT EXISTS idx_interactions_created_at ON interactions (created_at DESC);
