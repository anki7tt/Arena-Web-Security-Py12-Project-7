# Infrastructure Operations Telegram Bot (`Project 7`)

A non-blocking, RBAC-protected Telegram Bot microservice built with `pyTelegramBotAPI` (`telebot`) that enables authorized infrastructure operators to inspect real-time host telemetry, trigger multi-stage background data & vault pipelines without freezing the bot, and receive SHA-256 verified CSV reports remotely.

---

## Features & Security Architecture

1. **Role-Based Access Control (`bot/auth.py`)**:
   - Validates every incoming command and inline keyboard callback query against `WHITELISTED_ADMINS` loaded from `.env`.
   - Replies immediately with `403 Forbidden: Access Denied` to unauthorized users.
   - Records every unauthorized attempt (`user_id`, `username`, `attempted_command`, `event_type`, and UTC timestamp) in `logs/security_audit.log`.
2. **Event-Driven Controller (`bot/bot_controller.py`)**:
   - `/start`: Authenticates the operator and renders an interactive `InlineKeyboardMarkup` menu.
   - `/sysinfo`: Reports real-time OS identifier, architecture, Python version, memory usage, disk usage, and live pipeline state (`IDLE` or `RUNNING`).
   - `/run_pipeline`: Spawns the 3-stage workflow in a background daemon thread so `/sysinfo` and all other commands remain responsive immediately.
   - `/status` & `/help`: Displays pipeline state, last execution receipt, and valid commands.
   - Gracefully handles unrecognized commands, Telegram API timeouts, and missing environment variables without crashing.
3. **Mutex Execution Lock & Non-Blocking Concurrency (`pipeline/runner.py`)**:
   - Enforces a `threading.Lock` (`blocking=False`) to guarantee mutual exclusion.
   - Rejects overlapping `/run_pipeline` requests with `409 Conflict: Pipeline already running`.
4. **Live Progress Telemetry (Bonus)**:
   - Dynamically updates a single Telegram status message via `edit_message_text` across `Stage 1/3 Scraping` → `Stage 2/3 Vault Sorting` → `Stage 3/3 Complete`.
5. **Verified CSV Delivery**:
   - Automatically sends the generated CSV report via `send_document` with a receipt caption containing total record count, execution duration, quarantined file count, and the 64-character SHA-256 checksum.

---

## Project Structure

```text
Project 7/
├── bot/
│   ├── __init__.py
│   ├── auth.py             # Reusable RBAC gatekeeper & UTC security audit logger
│   ├── bot_controller.py   # Event-driven Telegram handlers, inline menus, live edits, CSV delivery
│   ├── config.py           # Environment loader (.env) & validation
│   └── sysinfo.py          # Cross-platform host telemetry (OS, arch, Python, RAM, disk, state)
├── pipeline/
│   ├── __init__.py
│   └── runner.py           # Thread-safe, mutex-locked 3-stage Scrape -> Vault -> CSV+SHA-256 pipeline
├── tests/
│   ├── __init__.py
│   └── test_bot.py         # Automated RBAC, concurrency, mutex lock, and pipeline tests
├── .env.example            # Safe environment variable template (NO real tokens)
├── .gitignore              # Excludes .env, logs/, vault/, reports/, staging/
├── main.py                 # Service entry point
├── requirements.txt        # Python dependencies
└── README.md               # Setup, usage, and demo checklist
```

---

## Installation & Configuration

### 1. Install Dependencies
```bash
cd "Project 7"
pip install -r requirements.txt
```

### 2. Configure Environment Variables (`.env`)
Copy `.env.example` to `.env` and set your own credentials (**never commit `.env` to Git**):

```bash
cp .env.example .env
```

Edit `.env`:
```env
TELEGRAM_BOT_TOKEN=9095769504:AAGzkK65WTzz8vsXxVoEh-FnzPa_Gi3aThM
WHITELISTED_ADMINS=8951731334
PIPELINE_TARGET_BOOKS=20
PIPELINE_SCRAPE_DELAY=0.35
```
- Get a bot token from `@BotFather` on Telegram.
- Get your numeric Telegram User ID from `@userinfobot` (or `@RawDataBot`).

---

## How to Run

### Start the Bot Microservice
```bash
python main.py
```

### Run Automated Unit & Concurrency Tests
```bash
python -m unittest discover -s tests -v
```

---

