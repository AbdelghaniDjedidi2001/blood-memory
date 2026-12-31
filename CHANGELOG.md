# Changelog

## 0.1.0

The first release. blood-memory gives an AI assistant a small, private memory, stored in one file on your computer.

### What it does

- Connects to Claude Code and Claude Desktop, with setup steps for both in the README.
- Runs as a local MCP server with five tools: `remember`, `recall`, `list_memories`, `update_memory` and `forget`.
- Saves each note with a title, a body, a kind (`note`, `decision`, `preference` or `task`) and an optional project.
- Searches titles and bodies. Accents are ignored, and if no whole word matches, it looks for part of a word.
- Warns when a title is already used in the same project.
- Keeps a note safe once it says the note was saved, even if the program is killed right after.
- Lets two AI apps use the same notes at the same time.

### Known limits

- Blood, the language it's written in, is early pre-alpha. This release needs Blood 0.0.28 exactly.
- There is no ready-made download. Build it from source by following the [README](README.md#try-it).
- It's tested on macOS 15 or later with Apple Silicon, and on Ubuntu 24.04.
- Search matches words, not meaning.
- Forgotten notes are hidden, not erased, and there is no tool to restore them yet.
- The database isn't encrypted. Don't save passwords, keys or customer data.
- Notes stay on one computer. There is no sync.
