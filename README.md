# blood-memory

**A small, private memory for your AI assistant, stored in one file on your computer.**

![Status: early development](https://img.shields.io/badge/status-early%20development-orange)
![License: MIT](https://img.shields.io/badge/license-MIT-blue)
[![Written in Blood](https://img.shields.io/badge/written%20in-Blood%200.0.28-8b0000)](https://github.com/anomalyco/blood)

AI assistants often lose the details between chats: what you decided, what you prefer, what still needs doing. blood-memory gives them a place to save short notes and find them again later. It's written in [Blood](https://github.com/anomalyco/blood), a new programming language.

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
    style program fill:none,stroke:#878787
    class tools,rules,storage,db done
```

Every part works today.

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

The AI app can call five tools:

| Tool | What it does | Status |
|---|---|---|
| `remember` | Saves a note with a title, text, type and project | Works |
| `recall` | Searches notes, best matches first | Works |
| `list_memories` | Shows recent notes, by project or type | Works |
| `update_memory` | Corrects an existing note | Works |
| `forget` | Hides a note, so a mistake can be undone | Works |

Search ignores accents, so `reunion` finds "Réunion". It also finds parts of words, so `مورد` finds "المورد".

The rules keep things tidy:

- A title can have 200 characters and a body 10,000. Accented and Arabic letters count as one character each.
- A note is a `note`, `decision`, `preference` or `task`.
- A search or list returns 10 notes unless the AI asks for more, and 50 at most.
- Saving a title that already exists in the same project still works, but the reply names the older note so the AI can update it instead.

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

3. Download this repository, open its folder in a terminal, and run the tests:

   ```sh
   blood test
   ```

4. Build the program and send it a short conversation, the way an AI app would. `BLOOD_MEMORY_DB` points it at a temporary database, so it leaves your real notes alone:

   ```sh
   blood build -o blood-memory
   printf '%s\n' \
     '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"test","version":"0"}}}' \
     '{"jsonrpc":"2.0","method":"notifications/initialized"}' \
     '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"remember","arguments":{"title":"Hello","body":"First note"}}}' \
     '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"recall","arguments":{"query":"hello"}}}' \
     | BLOOD_MEMORY_DB="$(mktemp -d)/test.db" ./blood-memory
   ```

   You should see three lines of JSON. The second says `Saved as memory 1.` and the third contains `First note`.

`blood run` starts the same server. It waits silently for messages on stdin; press Control-D to stop it.

## Connect it to Claude Code

Do this after building the program in [Try it](#try-it), from the same folder.

1. Copy the program to a fixed place:

   ```sh
   mkdir -p ~/.local/bin
   cp blood-memory ~/.local/bin/blood-memory
   ```

2. Add it to Claude Code for all your projects, then check that it says `Connected`:

   ```sh
   claude mcp add --scope user --transport stdio blood-memory -- "$HOME/.local/bin/blood-memory"
   claude mcp list
   ```

3. Start a new Claude Code session and try it:
   - "Use blood-memory to remember that I prefer short answers."
   - In **another** new session: "What does blood-memory remember about my preferences?"
   - "Forget that in blood-memory."

Name blood-memory in your message, because Claude Code also has a memory of its own.

If it doesn't connect, run `~/.local/bin/blood-memory` in a terminal. It should wait silently; press Control-D to stop it. To disconnect it, run `claude mcp remove --scope user blood-memory`. Your notes stay on your computer.

## Connect it to Claude Desktop

1. Copy the program to `~/.local/bin`, as in step 1 of [Connect it to Claude Code](#connect-it-to-claude-code).
2. In the menu bar, open Claude > Settings > Developer > Edit Config.
3. Add this, with your own Mac username. If the file already has other settings, keep them and add only the `mcpServers` part. If it already has `mcpServers`, add only the `blood-memory` part inside it:

   ```json
   {
     "mcpServers": {
       "blood-memory": {
         "command": "/Users/YOUR_NAME/.local/bin/blood-memory"
       }
     }
   }
   ```

   Write the complete path. `~` and `$HOME` may not work here.

4. Quit Claude completely with Command-Q, then open it again.
5. Ask it to use blood-memory to find a note. Claude Code and Claude Desktop share the same notes.

If it doesn't connect, check that you're signed in, then look in `~/Library/Logs/Claude`.

## Where notes are kept

Notes are saved in `~/.blood-memory/memory.db`. The program creates the `.blood-memory` folder so that only your user can open it. To use another file, set `BLOOD_MEMORY_DB` to its path.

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
│   ├── main.blood            Starts the MCP server and finds the database
│   ├── tools.blood           Describes the five tools and answers calls
│   ├── rules.blood           Checks input and limits results
│   ├── storage.blood         Saves and searches notes
│   └── *_tests.blood         Tests, beside the code they test
├── tests/
│   └── e2e.py                Tests the built program from the outside
├── .github/workflows/
│   └── test.yml              Runs the checks on GitHub for every push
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
