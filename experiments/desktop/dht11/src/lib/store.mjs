import { mkdirSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { DatabaseSync } from 'node:sqlite';

export const INTERVAL = 10 * 60_000;
export const RETRY_INTERVAL = 30_000;
export const HISTORY_SIGNAL = 'history.changed';
export const dataDir = resolve(process.env.DHT11_DATA_DIR ?? 'data');

let database;

export function db() {
  if (!database) {
    mkdirSync(dataDir, { recursive: true });
    database = new DatabaseSync(join(dataDir, 'readings.sqlite'));
    database.exec(`
      PRAGMA busy_timeout = 5000;
      PRAGMA journal_mode = WAL;
      CREATE TABLE IF NOT EXISTS readings (
        timestamp INTEGER PRIMARY KEY,
        temperature REAL NOT NULL,
        humidity REAL NOT NULL
      );
      CREATE TABLE IF NOT EXISTS collector (
        id INTEGER PRIMARY KEY CHECK(id = 1),
        attemptedAt INTEGER NOT NULL,
        nextAt INTEGER NOT NULL,
        error TEXT
      );
    `);
  }
  return database;
}

export function latestReading() {
  return db().prepare('SELECT * FROM readings ORDER BY timestamp DESC LIMIT 1').get() ?? null;
}

export function history(since, until) {
  return {
    samples: db().prepare('SELECT * FROM readings WHERE timestamp BETWEEN ? AND ? ORDER BY timestamp').all(since, until),
    latest: latestReading(),
    collector: db().prepare('SELECT attemptedAt, nextAt, error FROM collector WHERE id = 1').get() ?? null,
    interval: INTERVAL,
    now: Date.now(),
  };
}

export function saveReading(timestamp, temperature, humidity) {
  db().prepare('INSERT INTO readings VALUES (?, ?, ?)').run(timestamp, temperature, humidity);
}

export function saveStatus(attemptedAt, nextAt, error) {
  db().prepare(`
    INSERT INTO collector VALUES (1, ?, ?, ?)
    ON CONFLICT(id) DO UPDATE SET attemptedAt=excluded.attemptedAt, nextAt=excluded.nextAt, error=excluded.error
  `).run(attemptedAt, nextAt, error);
  writeFileSync(join(dataDir, HISTORY_SIGNAL), String(attemptedAt));
}
