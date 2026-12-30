# Architecture

blood-memory is one program with three layers. Each layer only calls the one below it. The AI app and the program exchange MCP messages, which are JSON sent over stdin and stdout.

```mermaid
flowchart TB
    app[AI app] <-->|MCP| program
    subgraph program [blood-memory]
        tools["Tools: src/tools.blood (planned)"]
        rules["Rules: src/rules.blood (planned)"]
        storage["Storage: src/storage.blood"]
        tools --> rules --> storage
    end
    program <--> db[(memory.db)]
    style program fill:none,stroke:#878787
```

| Layer | Its job | It must not |
|---|---|---|
| Tools | Describe the five tools, read requests, write replies | Contain SQL or decide what is valid |
| Rules | Reject bad input, warn about duplicates, limit results | Know about MCP or SQL |
| Storage | Create tables, save, search, update, hide | Know about MCP |

## Database

`memories` holds one row per note:

| Column | Meaning |
|---|---|
| `id` | Number that identifies the note |
| `title`, `body` | The text |
| `kind` | `note`, `decision`, `preference` or `task` |
| `project` | Project name, or empty |
| `created_at`, `updated_at` | Times in UTC |
| `deleted_at` | When the note was forgotten, or `NULL` |

`memories_fts` is a full-text index over `title` and `body`. Triggers keep it in step with `memories`, so no other code writes to it.

## How search works

1. Split the search text into words and quote each one, so symbols are never read as search syntax.
2. Look for notes that contain every word, best matches first.
3. If nothing matches, look for the search text anywhere in a title or body.

Step 3 exists because full-text search matches whole words. In Arabic, "ال" is attached to the word, so `مورد` alone would miss "المورد".

## Decisions

| Decision | Why | Cost |
|---|---|---|
| Local program over stdin and stdout | Nothing to host, no login needed | Doesn't work from a phone or website |
| One SQLite file | Easy to back up, and other SQLite tools can open it | One computer only |
| `synchronous = FULL` | A saved note survives a power cut | Saving is slightly slower |
| Forgetting hides the row | Mistakes can be undone | The text stays in the file |
| Keyword search only | No extra AI model needed | Misses notes that use different words |
| Blood pinned to 0.0.28 | Blood changes quickly before 1.0 | Upgrades are manual |

## Where the database will live

The planned default is `~/.blood-memory/memory.db`, in a folder only your user can open. The database file itself is created readable by other users of the computer, so the folder's permissions matter. An environment variable, `BLOOD_MEMORY_DB`, will override the path.
