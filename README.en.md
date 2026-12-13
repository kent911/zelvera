# Zelvera — Local AI Medical Assistant

**Languages:** [Русский](README.md) · English

A fully functional local application: AI chat, lab-result recognition
(photo/PDF/DOCX), a personal medical record, long-term assistant memory (L0–L3),
a scientific article database with RAG search, notes, health profiles,
reminders and an optional Telegram bot. All data stays local.
The assistant does not make diagnoses and does not replace a doctor.

## Tech stack

- Backend: Python 3.11+ / FastAPI + Uvicorn
- AI: Ollama (local, default) or any OpenAI-compatible API
- Frontend: HTML/CSS/JS without a bundler (wrapped into a desktop app via pywebview)
- Storage: SQLite (medical record, notes, audit, profiles, L0–L3 memory) + ChromaDB (articles)

## Architecture

```mermaid
graph TD
    UI["Frontend HTML/JS"] --> API["FastAPI :8000"]
    TG["Telegram bot"] --> API
    API --> LLM["llm.py chat and tools"]
    API --> VIS["OCR / vision"]
    API --> MEM["memory L0-L3"]
    API --> DB["SQLite medical.db"]
    API --> RAG["ChromaDB articles"]
    API --> KX["Kiwix offline Wikipedia"]
    LLM -->|"chat / tools"| LS["llama-server / OpenAI API"]
    LLM -->|"chat / tools"| OL["Ollama"]
    VIS --> OL
    RAG -->|"embeddings only"| OL
```

- Chat and function calling go to the selected backend: Ollama or an OpenAI-compatible API (llama-server).
- Photo recognition uses the same model as chat: one model handles both dialogue and images.
- Article embeddings go through the selected embeddings backend (Ollama by default; an OpenAI-compatible API or LM Studio with its own address and key can be chosen). llama-server / OpenAI does not talk to ChromaDB: the `search_articles` tool embeds the query, then searches ChromaDB.
- Data stays local in `data/` (SQLite + ChromaDB).

## Getting started

### Docker Compose (one command)

Requires Docker Engine and Docker Compose v2.

```bash
git clone https://github.com/kent911/zelvera.git
cd zelvera
docker compose up -d
```

Open http://127.0.0.1:8000 and create a login and password.

Data is written to `./data/` on the host (SQLite, photos, `settings.json`).
`.dockerignore` excludes `data/`, `.env`, and `.venv` from the image build.
Ollama models live in the Docker volume `ollama`.
The first run downloads `nomic-embed-text` and `gemma4:26b` (tens of GB) —
the UI is available immediately; chat works after `ollama-init` finishes.

NVIDIA GPU:

```bash
docker compose -f docker-compose.yml -f docker-compose.gpu.yml up -d
```

A different Ollama model:

```bash
OLLAMA_MODEL=qwen2.5:14b docker compose up -d
```

Chat via llama-server on the host (embeddings still use the Ollama container).
`bonsai2-27B` is an example local model name (not from Ollama Hub):

```bash
LLM_BACKEND=openai \
USER_LLM_BASE_URL=http://host.docker.internal:8080/v1 \
USER_LLM_MODEL=bonsai2-27B \
docker compose up -d
```

On Linux without Docker Desktop, `host.docker.internal` is already mapped in
`docker-compose.yml` (`extra_hosts: host.docker.internal:host-gateway`).
llama-server on the host must listen on `0.0.0.0`, not only `127.0.0.1`.

Stop without deleting data: `docker compose down`.

### Without Docker

### 1. Local model (Ollama)

```bash
# install Ollama: https://ollama.com
ollama pull gemma4:26b
ollama serve
```

Default models (configurable in `backend/.env`):
- chat and photo recognition (one model): `gemma4:26b`
- embeddings for articles: `nomic-embed-text` (`ollama pull nomic-embed-text`)

The model is kept in Ollama memory for 30 minutes (`OLLAMA_KEEP_ALIVE`,
default `30m`); otherwise the first request after idle pays the cold load
(~20 s for a 26b model).

### 2. Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

### 3. Start

```bash
python run.py
```

Open http://127.0.0.1:8000 in your browser.

`run.py` listens on `0.0.0.0:8000` and does **not** enable auto-reload — this
is the safe mode for a service (a reload during a bot answer loses the
message). For development enable it with `ZELVERA_DEV=1 python run.py`.
Host and port are set via `ZELVERA_HOST` and `ZELVERA_PORT`.

## Desktop window (Step 6, pywebview)

```bash
cd backend
pip install -r requirements-desktop.txt
cd ..
python desktop.py
```

Starts a local server in a background thread and opens a native window.
If no GUI backend is available, opens the app in the browser (fallback).

Platform requirements for the window:

- **Windows**: Microsoft Edge WebView2 (preinstalled on Win10/11).
- **macOS**: `pip install pyobjc`.
- **Linux (Debian/Ubuntu)**:
  ```bash
  sudo apt install libgirepository1.0-dev gir1.2-gtk-3.0 gir1.2-webkit2-4.1 python3-gi
  ```

## Windows build (.exe) and CI

A single executable for Windows is built with PyInstaller (`zelvera.spec`).

```bat
build_windows.bat
```

The script checks for Python 3.11+, installs dependencies from
`backend\requirements-desktop.txt` and builds the app into `dist\Zelvera\`.

GitHub Actions (`.github/workflows/build-windows.yml`) repeats the same build
on `windows-latest`, verifies that `Zelvera.exe` exists and uploads the
`Zelvera-windows` artifact — runs on push/PR or manually
(workflow_dispatch).

A separate workflow `.github/workflows/tests.yml` on `ubuntu-latest` runs
`pytest` (folder `backend/tests`): marker catalog, reference norms, Wikipedia
help cache and grounding, marker extraction, long-term memory L0–L3. Locally:

```bash
cd backend
pip install -r requirements-dev.txt
python -m pytest -q
```

## Backends (Ollama / OpenAI / LM Studio)

Chat and photo recognition use one model on the selected backend:

- **Ollama** — local models, default; address `http://localhost:11434`.
- **OpenAI / llama-server** — any OpenAI-compatible API, e.g.
  `http://192.168.1.100:8080` (`/v1` is appended automatically); a key is not required.
- **LM Studio** — local server `http://localhost:1234` (enable Developer → Start Server).

The chat/photo model is chosen in **AI settings** and must support images
(e.g. `gemma4:26b`). Article embeddings go through a separate backend:
Ollama (default, `nomic-embed-text`) or an OpenAI-compatible API / LM Studio
with its own address and key.

The same is set in `backend/.env`:

```env
LLM_BACKEND=ollama|openai|lmstudio
USER_LLM_BASE_URL=http://192.168.1.100:8080/v1
USER_LLM_MODEL=bonsai2-27B
```

Keys are stored only locally.

## API

Full HTTP API reference — [docs/API.en.md](docs/API.en.md). Key endpoints: `/api/chat` (SSE streaming), `/api/documents/extract`, `/api/records`, `/api/articles`, `/api/settings`.

## Backup

In the settings ("AI settings") there is a "Backup" section:

- **Save a copy** — downloads a ZIP archive with all data: `medical.db`
  (medical record, articles, notes, profile, reminders, audit, L0–L3 memory),
  `settings.json`, `auth.json`, the vector article database `chroma/`, and
  original lab photos `media/`. A SQLite WAL checkpoint runs before the copy;
- **Restore from a copy** — uploads the ZIP archive; the data is fully
  replaced (with confirmation). The archive is validated for integrity, the
  presence of `medical.db`, and safe member paths (zip-slip is rejected);
- all actions are written to the audit log (`backup_export`, `backup_import`).

## Step 2 — document processing

The "Lab photo" and "Document (PDF/DOCX)" buttons in the chat: the image is
recognized by the model (the same one as chat; it must support images),
PDF/DOCX are extracted locally. The LLM extracts health markers into JSON
`{name, value, unit, reference_range, status}` and shows a table in the UI.
The prompt includes the marker catalog (canonical names and synonyms);
unfamiliar markers are refined via the offline Wikipedia (Kiwix) with a
7-day cache.

## Step 3 — personal medical record (SQLite)

Recognized markers are saved automatically into `data/medical.db`
(`records` and `markers` tables). The "My medical card" tab: lab history,
trend charts with the norm corridor, comparison of two tests, a
marker-by-year report with an AI health assessment for the period. Critical
values are highlighted with a "⚠ Critical!" badge and the AI tool warns about
them at the start of a reply.

## Marker catalog and Wikipedia help

`backend/app/services/marker_catalog.py` — 51 markers, 16 categories,
242 synonyms: name normalization when writing, recognition prompts, trends.
If a marker is missing from the catalog, the help is taken from the offline
Wikipedia (Kiwix) and cached in SQLite for 7 days; Kiwix failures do not
affect the main answer.

## AI settings menu

The "AI settings" button in the side menu:

- backend: Ollama or an OpenAI-compatible API (llama-server);
- Ollama and/or llama-server address (`http://192.168.1.100:8080`, `/v1` is appended);
- "Refresh model list" — fetches models from the selected backend;
- choose the model (shared by chat and photo recognition) and the embedding model (can be typed manually);
- a separate embeddings backend: Ollama / OpenAI-compatible API / LM Studio, with its own address and key;
- the choice survives restarts (`data/settings.json`); takes priority over `.env`.

## Step 4 — scientific article database (ChromaDB / RAG)

Upload PDF/DOCX/TXT → the text is split into overlapping chunks, embeddings
are computed per chunk (backend chosen in **AI settings**; Ollama
`nomic-embed-text` by default), the LLM writes a short summary. Chunks are
stored in ChromaDB (cosine metric), metadata in SQLite. Semantic search
returns relevant fragments that can be discussed with the AI.

## Step 5 — analytical report "labs ↔ articles"

The "Analytical report" button in the chat:

1. Takes the current markers from the medical record (latest value of each marker).
2. Embeds them and finds relevant scientific fragments in ChromaDB.
3. The LLM composes a personalized report: marker overview → comparison with
   scientific data → what to track → disclaimer.

The assistant does not make diagnoses and does not prescribe treatment; every
report ends with a disclaimer about consulting a doctor.

## Notes — AI takeaways on articles

The AI in chat is a language model; it does not write to the database itself.
Saving is done by the UI:

- In the chat press "Save takeaway" — a window with the latest AI reply opens,
  choose an article (optional) and save it to the database.
- The "Notes" tab in the side menu — all saved takeaways with a date
  and article binding; they can be deleted.
- A note is bound to an article automatically if the dialog was started with
  the "Discuss with AI" or "Ask AI about this fragment" button.

## AI tools (function calling)

The chat supports tool calls. Most tools only read data; writes to the
database are limited to `save_analysis_to_card` and `save_memory_fact`:

- `search_articles(query, limit)` — semantic search over the scientific article database;
- `list_articles()` — list of uploaded articles;
- `get_medical_card(days)` — current markers from the active profile's
  medical record (optionally — for the last N days);
- `get_profile()` — profile details: name, birth year and age, blood type,
  height, weight (also injected into the chat system context);
- `get_marker_trends(marker, days)` — marker dynamics over dates,
  number of measurements and trend direction;
- `check_marker_norm(marker, value, unit, sex, age)` — checks a value against
  the reference-norms reference (sex- and age-aware);
- `save_analysis_to_card(markers, date)` — saves discussed markers to the
  medical card as a single record;
- `search_wikipedia(query, limit)` and `list_kiwix_books()` — search in the
  offline Wikipedia (Kiwix);
- `search_memory(query)` / `list_memory()` — long-term memory facts for the profile;
- `save_memory_fact(category, key, value)` — remember a fact when the user
  explicitly asks (not one-off lab numbers).

The record-reading tools (`get_medical_card`, `get_marker_trends`,
`check_marker_norm`) automatically add Wikipedia help for markers missing from
the catalog (see the section above).

Tools work with the single health profile: edit the profile in the header
(pencil button) and the AI will answer based on that profile's data.

Supported by both backends: Ollama (`tools`) and the OpenAI-compatible API
(`tools`). If the model does not support tools or they are unavailable,
the chat automatically falls back to a plain answer without tools.

## Long-term assistant memory (L0–L3)

A local analogue of hierarchical agent memory. Everything lives in
`data/medical.db`, no cloud:

- **L0** — raw dialogue turns (`memory_messages`);
- **L1** — lasting facts: allergies, habits, complaints, medications
  (`memory_facts`); one-off lab numbers are not stored here — they belong
  in the medical card;
- **L2** — compressed recaps of recent dialogues (`memory_summaries`);
- **L3** — a short profile portrait (`memory_profile`).

After a chat reply (web and Telegram) facts are extracted in the background.
Relevant L1–L3 facts are injected into the system context of the next question.
The "Memory" tab shows facts and the portrait; they can be edited by hand.

## Action audit

The "Action audit" tab in the "Logs and errors" window shows the history of
user actions (SQLite, table `audit_log`):

- chat queries and the analytical report;
- document recognition (photo/PDF/DOCX) and adding records to the card;
- article upload/deletion and searching them;
- saving/deleting/exporting notes;
- editing the health profile (name, birth year, sex, height, weight, blood type);
- creating/deleting lab-retest reminders;
- changing settings and downloading models;
- AI tool calls (function calling);
- exporting the medical record to PDF;
- frontend errors.

Filtering by action type and full log cleanup are available.

## Health profile

The app works with a single profile — for one person. The header on the left
shows the profile name; the pencil button opens editing:

- profile fields: name, birth year, sex, height, weight, blood type;
  sex is passed into marker-norm checks (same as age from birth year);
- all data (medical record, reminders, L0–L3 memory, AI tools) is tied to this profile;
- the blood type is stored normalized, e.g. `A(II) Rh+`;

## Lab-retest reminders

In the "My medical card" tab:

- add a reminder: a marker plus an interval in days (for example, "Hemoglobin,
  every 30 days");
- when a new record with this marker appears, the reminder records the
  date (`last_reported` updates automatically);
- the reminder tells you in how many days the test should be retaken
  (or flags an overdue item).

## Telegram bot

An optional long-polling bot (no public HTTPS or webhooks required). It
starts together with the server when a token and a list of allowed Telegram
IDs are set.

Setup:

1. Create a bot via `@BotFather` and get the token.
2. In "Settings" → "Telegram bot" paste the token and your Telegram ID
   (get your ID via `@userinfobot`) and press "Check token".
3. Choose whether you need voice messages and re-test reminders, then save.

Features: text chat with the AI (using your medical card, articles and long-term memory),
a photo of a lab report with recognition and confirmation before saving to
the card (send it as a photo or as an image file — files are not compressed
and are recognized more accurately), voice messages (recognition via
faster-whisper, spoken answers via
edge-tts, packages from `backend/requirements-voice.txt`) and push reminders.
L0–L3 facts are shared with the web Memory tab: `/memory` lists them,
`/reset` clears only the Telegram dialog history.

The bot replies only to users on the allow-list. The token is stored in
`backend/.env` or the data folder (never committed to git).

If the container has no direct access to `api.telegram.org` (requests time
out), set an HTTP/SOCKS proxy in the "Proxy for Telegram" field or via the
`TELEGRAM_PROXY` variable (e.g. `socks5h://host:10808`). When
`TELEGRAM_PROXY` is unset, the system proxy from `HTTPS_PROXY`/`ALL_PROXY`
is used (the systemd unit reads `/etc/environment`; local addresses from
`NO_PROXY` go direct). The app itself bypasses the proxy for this machine's
addresses and private networks (`127.0.0.1`, `localhost`, `192.168.*`,
`10.*`, `172.16-31.*`, `*.local`), so Ollama, llama-server and kiwix-serve
stay reachable even when the proxy is down. The local network always goes
direct; the proxy is used only for external addresses (Telegram and GitHub).
For GitHub updates the proxy is configured separately via the "Proxy for
GitHub" field (or `GITHUB_PROXY`); `update-zelvera.sh` reads it from
`data/settings.json`. An empty field means git reaches github.com directly. SOCKS proxies require the `socksio` package (already
in `requirements.txt`). A common cause of timeouts is unreachable IPv6 while
`api.telegram.org` has an AAAA record: by default the bot connects over IPv4
only (the "Connect over IPv4 only" setting, `TELEGRAM_FORCE_IPV4`).

If the bot answers only every other message, check whether two processes poll
the same bot at once (`pgrep -af uvicorn`, `systemctl status zelvera`):
Telegram delivers updates to only one of them. The bot holds a lock file
`data/telegram.lock` and a second instance will not start polling; the log
will show "another process is already polling the bot".

## Voice input

The chat has a microphone button — speech recognition via
`webkitSpeechRecognition` (available in Chrome/Edge). The recognized text is
inserted into the input field. If the browser does not support recognition,
the button is hidden.

## Quick suggestions (onboarding)

At the start of a new dialog, chips with example questions appear under the
greeting ("Show my latest lab results", "How has my cholesterol changed over
the last month?", etc.). Clicking a chip sends the question to the chat. The
chips disappear after the first message and reappear when "New dialog" is pressed.

## Roadmap (next steps)

Possible next steps (not prioritized):

- "Monthly summary" auto-digest — an LLM summary of marker dynamics over 30 days;
- notifications for reminders on app startup.

## Structure

```
backend/app/      # FastAPI: routes/ (HTTP endpoints) and services/ (LLM, RAG, memory, bot, DB)
backend/tests/    # pytest
frontend/         # builder-less HTML/CSS/JS UI
deploy/proxmox/   # deployment scripts (install, update, Caddy, systemd)
data/             # databases (SQLite, ChromaDB) — not in git
```

## Security

- The app runs only locally.
- Medical data in `data/` is excluded from git.
- One user: on first open, create a username and password. After that all
  `/api/*` routes require a cookie session. The password is stored as a PBKDF2
  hash in `data/auth.json`. After 5 failed logins the account is locked for
  15 minutes. Changing the password signs out other sessions. `GET /api/settings`
  does not return SMTP/Telegram/API secrets. Session cookie: HttpOnly,
  SameSite=Lax; `Secure` only when the request is already HTTPS (plain
  `:8000` keeps working).
- If the password is forgotten: on the login screen use “Forgot password?” —
  a code is emailed to the address from AI settings (SMTP + recovery email).
  The code is valid for 15 minutes. Without SMTP you can still delete
  `data/auth.json` in the container and create the account again.
- On LAN, terminate TLS with Caddy (`deploy/proxmox/Caddyfile`, internal CA).
  Do not use public Wi-Fi when working with lab results without HTTPS.

## Contact

- Email: kron911911@gmail.com
- Telegram: @Kent911
- GitHub: https://github.com/kent911/zelvera

## License

Copyright (c) 2026 Chernomurov Egor Mikhailovich. All rights reserved.

The software, its source code and documentation are the exclusive property of
the rights holder (Chernomurov Egor Mikhailovich). Copying, modification,
distribution and commercial use without written permission are prohibited. See
`LICENSE.txt` for details.
