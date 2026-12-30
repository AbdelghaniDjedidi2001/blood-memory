# blood-memory

**A small, private memory for your AI assistant, stored in one file on your computer.**

![Status: early development](https://img.shields.io/badge/status-early%20development-orange)
![License: MIT](https://img.shields.io/badge/license-MIT-blue)
[![Written in Blood](https://img.shields.io/badge/written%20in-Blood%200.0.28-8b0000)](https://github.com/anomalyco/blood)

AI assistants often lose the details between chats: what you decided, what you prefer, what still needs doing. blood-memory gives them a place to save short notes and find them again later. It's written in [Blood](https://github.com/anomalyco/blood), a new programming language.

> [!NOTE]
> **You can't connect this to an AI app yet.** Saving, searching, updating and forgetting notes work and are tested. The part that connects to Claude comes next. See the [roadmap](docs/roadmap.md).

## How it works

Your AI app starts blood-memory as a small background program and talks to it through [MCP](https://modelcontextprotocol.io), the open protocol AI apps use to call tools.

```mermaid
flowchart LR
    you([You]) <--> app[AI app<br/>such as Claude]
    app <-->|MCP| tools

    subgraph program [blood-memory]
        direction LR
        tools[Tools<br/>what the AI can call] --> rules[Rules<br/>checks and limits]
        rules --> storage[Storage<br/>save and search]
    end

    storage <--> db[(memory.db<br/>on your computer)]

    classDef done fill:#d5f0e3,stroke:#0f6e56,color:#04342c
    classDef next fill:#fff1d6,stroke:#854f0b,color:#412402
    style program fill:none,stroke:#878787
    class storage,db done
    class tools,rules next
```

Green parts work today. Yellow parts are next.

### Example: finding an old decision

```mermaid
sequenceDiagram
    actor You
    participant AI as AI app
    participant BM as blood-memory
    participant DB as memory.db

    You->>AI: Which database did we choose?
    AI->>BM: recall "database"
    BM->>DB: Search the notes
    DB-->>BM: Best matches
    BM-->>AI: "We chose SQLite because it is one local file"
    AI-->>You: You chose SQLite, because it is one local file.
```

## Tools

The AI app will be able to call five tools:

| Tool | What it does | Status |
|---|---|---|
| `remember` | Saves a note with a title, text, type and project | Storage ready |
| `recall` | Searches notes, best matches first | Storage ready |
| `update_memory` | Corrects an existing note | Storage ready |
| `forget` | Hides a note, so a mistake can be undone | Storage ready |
| `list_memories` | Shows recent notes, by project or type | Planned |

Search ignores accents, so `reunion` finds "Réunion". It also finds parts of words, so `مورد` finds "المورد".

## Try it

You need a Mac with Apple Silicon (M1 or newer) and macOS 15 or later. Blood also runs on [Linux](https://github.com/anomalyco/blood#get-started).

1. Install Apple's command line tools, if you don't have them:

   ```sh
   xcode-select --install
   ```

2. Install Blood, then the version this project uses:

   ```sh
   curl -fsSL https://blood-lang.org/install.sh | sh
   export PATH="$HOME/.blood/bin:$PATH"
   blood toolchain install 0.0.28
   ```

3. Download this repository, open its folder in a terminal, and run:

   ```sh
   blood test
   blood run
   ```

`blood run` starts a short demo. It uses a temporary database, so it leaves nothing behind:

```text
recall "sqlite" -> [decision] Database choice: We chose SQLite because it is one local file
recall "reunion" -> [note] Réunion fournisseur: Le café est livré chaque lundi
recall "مورد" -> [task] موعد: اجتماع مع المورد يوم الأحد
recall "tested" -> [decision] Database choice: We chose SQLite and tested it
recall "tested" -> nothing found
```

The last line is empty on purpose: the demo forgets that note just before searching again.

## What is Blood?

[Blood](https://github.com/anomalyco/blood) is an open source, general-purpose programming language that compiles to native programs and WebAssembly. It suits this project for three reasons:

- **The main parts are included.** Blood comes with its own MCP and SQLite libraries.
- **It builds one small program.** There is no separate database or runtime to install.
- **It's easy to test.** Tests can swap the real database for a temporary one in memory.

Blood is also very new. Its authors call it early pre-alpha, and updates can break existing code, so this project stays on version 0.0.28 until we choose to upgrade.

Learn more: [website](https://blood-lang.org) · [guide](https://github.com/anomalyco/blood/blob/dev/docs/guide/README.md) · [examples](https://github.com/anomalyco/blood/blob/dev/examples/README.md)

blood-memory is an independent project and isn't affiliated with the Blood team.

## Privacy

- blood-memory has no network code. Your notes stay in a database file on your computer.
- When your AI app recalls a note, that note becomes part of your chat and is sent to your AI provider.
- The database isn't encrypted, and forgotten notes are hidden rather than erased. **Don't save passwords, keys or customer data.**

## Project layout

```text
blood-memory/
├── src/
│   ├── main.blood            Demo program, later the MCP server
│   ├── storage.blood         Saves and searches notes
│   └── storage_tests.blood   Tests for storage
├── docs/
│   ├── architecture.md       How it's designed, and why
│   └── roadmap.md            What to build next, step by step
├── CLAUDE.md                 Instructions for Claude Code
├── CONTRIBUTING.md           How to help
├── package.blood             Project settings and dependencies
└── package.lock              Exact dependency versions
```

## Contributing

Ideas, bug reports and pull requests are welcome. Start with [CONTRIBUTING.md](CONTRIBUTING.md), then pick a task from the [roadmap](docs/roadmap.md).

## License

[MIT](LICENSE)
