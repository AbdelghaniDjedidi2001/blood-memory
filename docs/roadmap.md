# Roadmap

Work through the phases in order. Each one ends with something you can check.

If you use Claude Code, start with: *"Read CLAUDE.md and docs/architecture.md, then do phase 1 of docs/roadmap.md."*

## Phase 1: finish storage

- [x] Create the database and search index
- [x] Save, search, update and forget notes
- [x] Test with accents, Arabic, symbols and reopening the file
- [ ] Add `recent(project, kind, limit)` for the `list_memories` tool
- [ ] Return an error when `update` or `forget` gets an unknown id
- [ ] Include `created_at` and `updated_at` in results

**Done when** `blood test` covers each new function.

## Phase 2: rules

Create `src/rules.blood` and `src/rules_tests.blood`.

- [ ] Reject an empty title or body
- [ ] Limit a title to 200 characters and a body to 10,000
- [ ] Accept only the kinds `note`, `decision`, `preference` and `task`
- [ ] Return 10 results by default and 50 at most
- [ ] Warn when a note with the same title exists in the same project

**Done when** every rule has one test that passes the check and one that fails it.

## Phase 3: MCP tools

Create `src/tools.blood` and turn `src/main.blood` into the server.

- [ ] Add Blood's `mcp` and `mcp.stdio` packages
- [ ] Describe the five tools and their inputs
- [ ] Connect each tool to the rules layer
- [ ] Open `~/.blood-memory/memory.db`, creating the folder with owner-only access
- [ ] Support `BLOOD_MEMORY_DB` for a different path
- [ ] Write logs to stderr only, because stdout carries MCP messages

**Done when** the server answers a tool list request and all five tools.

## Phase 4: full test

- [ ] Send a full conversation of requests to the built program and check the replies
- [ ] Check bad input: broken JSON, unknown tools, missing fields
- [ ] Stop the program, start it again, and check that notes are still there

**Done when** one command runs all of this.

## Phase 5: connect and release

- [ ] Connect to Claude Code and Claude Desktop, and write setup steps in the README
- [ ] Run the tests on GitHub for every pull request
- [ ] Publish version 0.1.0 with a Mac download

**Done when** a new user can go from the README to a saved note without help.

## Later

- Search by meaning, not only by words
- Export and import notes
- Erase forgotten notes permanently
- Sync between computers
