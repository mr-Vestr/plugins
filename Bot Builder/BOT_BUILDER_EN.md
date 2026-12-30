## **🤖 Bot Builder — a full Telegram bot builder and runtime right inside Telegram**

**Bot Builder** turns exteraGram and AyuGram into a platform for creating, configuring, running, and sharing Telegram bots without an external server. Build bot logic visually using triggers, messages, and handlers — or run any custom Python bot inside isolated sandboxes with dedicated libraries and files.

---

### **🌟 Features:**

- Create bots with a token from @BotFather and manage an unlimited number of bots directly inside Telegram;
- Visual logic builder: **triggers** (commands, text, callbacks), **messages** (text, media, inline buttons, links with URL editing and highlighting in the formatting menu), and **handlers** (multi-step workflows, parallel message handling, expanded "If / Then" conditions, replace/append modes for user table cells, and the "Python Code" step in an isolated sandbox);
- **Built-in chat with bot users** (for both builder and custom Python bots): text, photos, videos, albums, voice and video messages, audio, documents, stickers, GIFs, polls, checklists, reactions, and replies with full formatting preserved in both directions (including media captions);
- **Chat history saving**: "Save chats" toggle in the bot's Data section with a delete-history confirmation dialog when turned off and a warning when opening a chat with saving disabled;
- **Export & import**: share finished builder bots or import any Python bot from a `.py` / `.zip` file or pasted code;
- **Custom Python bots** running in isolated sandboxes with their own `files` folder and `deps` libraries directory;
- **Library manager**: install packages, remove them, check updates individually, or batch-update via "Check all updates";
- **Sandbox file manager**: add files and photos, create and rename folders, and edit text files in place;
- **Broadcasts**: send messages to bot users with flexible audience selection;
- **User data**: temporary variables (with configurable TTL), persistent user table with custom columns, state tags, and user blocking;
- **Statistics & logs**: overall summary across all bots, per-bot analytics, user cards with one-tap profile opening from the avatar and a chat button, and size-limited event/error logs;
- **Interactive onboarding tour**: guided walkthroughs for both builder and custom Python bot settings;
- **"Run bots in background"** in exteraGram and AyuGram: shared across all bots, turns on automatically while bots are running, turns off when all stop, and keeps its state after plugin updates;
- **Update checks, built-in documentation button (RU / EN), and support for 40 Telegram languages** (plus automatic system language detection).

---

### **⚙️ Main sections:**

#### For builder bots:
- **Triggers** — rules for commands, text messages, or button callbacks;
- **Messages** — response templates, media, inline keyboards, and rich text formatting with links used inside workflows;
- **Handlers** — chains of steps (send/forward messages, "If / Then" conditions checking ID, text, name, username, language, Premium status, and bot flag, variables, states, user table cells with replace/append modes, blocking, and "Python Code" step);
- **Broadcasts** — compose and send messages to the bot's user base;
- **Statistics / Users / Log** — monitor activity, user cards with avatar profile opening and built-in chat, "Save chats" toggle, custom data columns, states, and runtime logs;
- **Export / Import** — save and transfer bots between devices and users.

#### For custom Python bots:
- **Source Code** — built-in editor with automatic token and dependency detection on save;
- **Libraries** — manage packages in the bot's isolated `deps` directory and check for updates;
- **Files & Database** — browse folders/files in the sandbox (`files`) and edit text files;
- **Statistics & Chat** — user cards, avatar profile opening, and built-in chat displaying messages and media;
- **Log / Export / Delete** — runtime diagnostics, export, and cleanup.

---

### **🧩 Custom bots & code (developer & AI reference):**

#### A. Custom Python bots (full standalone Python bot)
- **Isolation & layout:** each custom bot runs inside its own sandbox containing:
  - `bot.py` — bot entry point / source code;
  - `deps/` — isolated directory for this bot's installed Python packages;
  - `files/` — storage directory for user files, databases (SQLite/JSON), media, and configs.
- **Token:** optional when importing — if a token matching `123456789:AA...` exists in the source code, Bot Builder detects it automatically on save and fetches the bot's name, username, description, and avatar.
- **Libraries:** use Python's standard library or install third-party packages (`requests`, `aiogram`, `python-telegram-bot`, etc.) from **Libraries**. After saving updated code, new libraries and token changes are picked up automatically.
- **Data storage:** keep all paths relative to the bot sandbox (`files/`). Avoid hardcoded PC/server paths.
- **Guidelines for AI generating or adapting bots:**
  - Handle network errors and timeouts gracefully (long polling / retries) instead of crashing on transient failures;
  - Do not use interactive `input()` or GUI libraries — bots run headless on Android (Chaquopy);
  - Emit clear output via `print` or `logging` — events and tracebacks appear in the bot log;
  - List external dependencies explicitly when using third-party packages.

#### B. "Python Code" step inside builder bots
Code runs in the handler thread via `exec(code, {"__builtins__": __builtins__}, env)` with these `env` bindings:

- **Context:**
  - `bot_id` (`str`), `token` (`str`), `user` (`dict`), `uid` (`str`);
  - `chat_id` (`int | None`), `message_id` (`int | None`), `text` (`str` — message text or `callback_data`);
  - `states` (`list[str]`), `vars` (`dict[str, str]`), `data` (`dict[str, str]`) — snapshot taken when the step starts.
- **Messaging & logging:**
  - `send(tid, t)` — sends text via `sendMessage`;
  - `forward(tid)` — forwards the current message via `forwardMessage`;
  - `log(t, lvl="INFO")` — writes to the bot log (`"INFO"`, `"WARN"`, `"ERROR"`).
- **Temporary variables (TTL):**
  - `get_var(k) -> str`
  - `set_var(k, v, ttl_hours=12, mode="set")` (`mode`: `"set"`, `"add"`, `"append"`; `ttl_hours <= 0` never expires)
  - `del_var(k)` (`"*"` or `""` clears all)
- **States (tags):**
  - `has_state(s) -> bool`, `add_state(s)`, `remove_state(s)` (`"*"` or `""` clears all)
- **Persistent user table:**
  - `get_cell(col) -> str`, `set_cell(col, v)`, `delete_cell(col)`
- **Blocking:**
  - `block(flag=True)`

> Note: `states`, `vars`, and `data` are snapshots taken before the step executes. Calls to `set_var`/`add_state`/`set_cell` persist immediately, while the local snapshot variables remain unchanged for the rest of the current step run.

---

### **📲 How to use:**

1. Install the latest version of [exteraGram](https://t.me/exteraGram) or [AyuGram](https://t.me/AyuGramReleases) with plugin support.
2. Send the plugin file to any chat and tap "Install".
3. Open plugin settings → **"Bot Builder"** → create a bot with a token or import an existing bot.
4. To keep bots running in the background, enable background mode (in exteraGram — toggle in plugin settings; in AyuGram — via Keep Alive Service settings and notifications).

---

[![download](https://github.com/user-attachments/assets/26cf511b-0c91-4d31-938b-a2a6faa890a2)](https://t.me/I_am_Vestr/143)ㅤ[![canal](https://github.com/user-attachments/assets/05613a8b-489c-4652-8181-fbe80856d841)](https://t.me/I_am_Vestr)
