# Zelvera API

Full HTTP API reference (English).

## API

| Method | Path | Description |
|---|---|---|
| GET | `/api/auth/status` | Whether a user exists and the session is active |
| POST | `/api/auth/setup` | Create the single username and password |
| POST | `/api/auth/login` | Sign in |
| POST | `/api/auth/logout` | Sign out |
| POST | `/api/auth/password` | Change password |
| POST | `/api/auth/reset/request` | Send a password-reset code by email |
| POST | `/api/auth/reset/confirm` | Change password using the email code |
| GET | `/api/health` | Status and active model |
| GET | `/api/config` | Current backend/model for the UI |
| POST | `/api/chat` | Chat; the reply streams via SSE (`data: {content}`) |
| POST | `/api/documents/extract` | Photo/PDF/DOCX → recognized text + health markers (JSON) |
| POST | `/api/records` | Save a lab-result record (markers) to the medical record |
| GET | `/api/records` | List of record cards (`?profile_id=` — profile only, `critical_count`) |
| GET | `/api/records/trends` | Marker dynamics over dates (`?profile_id=`), including the norm corridor `ref_low`/`ref_high` |
| GET | `/api/records/compare` | Compare two records (`?a=&b=`) — per-marker changes |
| GET | `/api/records/longterm` | Per-year marker summary for a period (`?from=&to=`) |
| POST | `/api/records/longterm/report` | AI health report for the period based on the yearly summary (SSE stream) |
| GET | `/api/records/export.pdf` | Export the medical record to PDF (`?profile_id=`) |
| GET | `/api/records/{id}` | Record with markers (critical ones have the `critical` field) |
| GET | `/api/records/{id}/image` | Original scan photo attached to the record |
| DELETE | `/api/records/{id}` | Delete a record from the card |
| GET | `/api/markers/catalog` | Marker catalog: categories, canonical names, synonyms |
| POST | `/api/articles` | Upload a scientific article (PDF/DOCX/TXT) → chunks + embeddings + summary |
| GET | `/api/articles` | List of articles |
| POST | `/api/articles/search` | Semantic search across all articles |
| POST | `/api/articles/{id}/search` | Search inside one article (for "Discuss with AI") |
| DELETE | `/api/articles/{id}` | Delete an article |
| POST | `/api/analysis` | Analytical report "labs ↔ articles" (SSE streaming, `?profile_id=`) |
| GET | `/api/settings` | Current AI settings (secrets masked) |
| POST | `/api/settings` | Save selected models and parameters |
| POST | `/api/settings/ollama-models` | List of models from a running Ollama |
| POST | `/api/settings/openai-models` | List of models from an OpenAI-compatible API (llama-server) |
| POST | `/api/settings/kiwix-books` | Check Kiwix and list ZIM books |
| GET | `/api/kiwix/image` | Proxy images from ZIM articles (`?zim=&path=`) |
| POST | `/api/settings/telegram-test` | Validate the Telegram bot token (`getMe`) |
| GET | `/api/settings/telegram-status` | Telegram bot status: configured/running, STT/TTS |
| POST | `/api/settings/smtp-test` | Test SMTP for password reset |
| GET | `/api/logs` | Latest lines of the app log |
| GET | `/api/logs/download` | Download the log (.log) |
| POST | `/api/logs/client` | Write a frontend error into the log/audit |
| DELETE | `/api/logs` | Clear the app log |
| GET | `/api/logs/kiwix` | Wikipedia tool trace (`data/kiwix.log`) |
| GET | `/api/logs/kiwix/download` | Download the Kiwix request log |
| DELETE | `/api/logs/kiwix` | Clear the Kiwix request log |
| GET | `/api/notes` | List of notes (AI takeaways) |
| POST | `/api/notes` | Save a note (can be linked to an article) |
| DELETE | `/api/notes/{id}` | Delete a note |
| GET | `/api/memory` | Long-term memory snapshot (facts, recaps, portrait) |
| POST | `/api/memory/facts` | Add/update a fact (L1) |
| DELETE | `/api/memory/facts/{id}` | Delete a fact |
| DELETE | `/api/memory` | Clear profile memory (L0–L3) |
| GET | `/api/notes/export.pdf` | Export notes to PDF |
| GET | `/api/profiles` | List of profiles + current (single profile) |
| POST | `/api/profiles` | Not supported: there is always a single profile (403) |
| PATCH | `/api/profiles/{id}` | Update a profile (name, birth_year, sex, height_cm, weight_kg, blood_type) |
| POST | `/api/profiles/{id}/activate` | Make a profile current |
| GET | `/api/profiles/current` | Current profile |
| DELETE | `/api/profiles/{id}` | Not supported: there is always a single profile (403) |
| GET | `/api/reminders` | List of reminders (`?profile_id=`) |
| POST | `/api/reminders` | Create a lab-retest reminder |
| DELETE | `/api/reminders/{id}` | Delete a reminder |
| GET | `/api/audit` | Audit log of actions (with type filter) |
| DELETE | `/api/audit` | Clear the audit log |
| GET | `/api/backup/export` | Download a ZIP archive of all data (DB, photos, articles, settings) |
| POST | `/api/backup/import` | Restore data from a ZIP archive |
