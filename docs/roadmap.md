# Build plan

This file takes blood-memory from "storage works" to "Claude can use it". It has 6 phases and 26 small tasks. Do them in order.

**Progress**

| Phase | Result | Tasks |
|---|---|---|
| [0. Set up](#phase-0-set-up) | The project runs on your Mac and GitHub tests every push | 3 |
| [1. Storage](#phase-1-finish-storage) | Every database function is ready | 4 |
| [2. Rules](#phase-2-rules) | Bad input is rejected with a clear message | 5 |
| [3. MCP server](#phase-3-mcp-server) | An AI app can call the five tools | 6 |
| [4. Full test](#phase-4-full-test) | The built program is tested from the outside | 4 |
| [5. Connect and release](#phase-5-connect-and-release) | Claude uses it, and other people can install it | 4 |

Already done: creating the database, saving, searching, updating and forgetting notes.

---

## How to use this file

**You:** open Claude Code in the project folder and send one message per task:

> Read CLAUDE.md and docs/roadmap.md. Do task 1.1 only. Follow the task loop, commit, then stop and tell me what changed.

Read the summary, then ask for the next task. Start a new Claude Code session for each phase, so old details don't get in the way.

Tasks marked **(you)** need your hands or your accounts. Claude Code can't finish those alone.

### The task loop

Claude Code follows these steps for every task:

1. **Check the start.** Run `git status`. If there are changes you didn't make, stop and ask.
2. **Read** the task and the files it names. Look up Blood names with `blood show --sig NAME` or `blood guide TOPIC`. Don't guess.
3. **Write the tests first**, from the task's test list. Run them and see them fail.
4. **Write the code** until the tests pass. Change only what the task needs.
5. **Run the checks** below. Fix the cause of a failure, never the test, unless the test itself is wrong. If you change a test, say why.
6. **Tick the box** for this task in this file.
7. **Commit** with the message given in the task.
8. **Stop** and report: what changed, the test result, and anything surprising.

### The checks

```sh
blood check   # must print "ok: check"
blood test    # must print failed=0 and refused=0
blood lint    # see the exception below
```

> [!IMPORTANT]
> **Lint exception for phases 1 and 2.** `blood lint` will warn `unwired_export`, "built and never wired in", because phase 3 is what uses the new functions. That warning is expected until task 3.5. **Don't delete the functions, and don't add fake calls to hide it.** Fix every other warning. From task 3.5 on, lint must print `0 lint findings`.

`refused=` matters as much as `failed=`. It counts tests that didn't compile, so they never ran.

### If you get stuck

Try three different fixes at most. Then stop, and report the exact error, what you tried and what you think is wrong. Don't remove a feature, skip a test or change the Blood version to get past a problem.

### Commit rules

- One task, one commit. Never mix two tasks.
- Before committing, run `git status` and `git diff`. Add files by name, not with `git add .`.
- Never commit a `.db` file, a built program, a password or a key.
- Never use `git push --force` or rewrite commits that are already on GitHub.
- Claude Code commits. **You push**, after reading the result: `git push`. Then check that the GitHub tests are green.

To undo the last task before you push it, run `git revert HEAD`. This keeps the history.

### Rules for all code

1. Tools call rules, and rules call storage. Never skip a layer.
2. SQL appears only in `src/storage.blood`. Values go in with `?`, never pasted into the SQL text.
3. Once the server exists, only the MCP library writes to stdout. Logs go to stderr with `std.sys.Stdio.eprintln`.
4. Never write a note's text to a log.
5. No network code.
6. Tests use `sql.sqlite.Memory`. They never touch the real `~/.blood-memory` folder.

### Blood facts that save time

These were checked on Blood 0.0.28:

| Situation | What works |
|---|---|
| Importing a name | There is no `use` or `import`. Write the full path, such as `memory.storage.NewMemory`. |
| Ignoring a returned value | `let _ = f()?` |
| Testing that a call fails, when it can fail in **one** way | `(try f()).is_err()` |
| Testing that a call fails, when it can fail in **several** ways | `let r: Option<T> = try f()` then `assert r.is_none()` |
| Catching one error and passing on the rest | A last arm of `_ => ?` |
| Printing an error | `${std.text.show(err)}`, inside a `catch` that handles only one error type |
| Mapping an `Option` | `x.map() { move m => m.id }` |
| Copying a `str` you only borrowed | `.clone()`. `str` has no `.to_owned()`. |
| Counting characters | Loop over `s.chars()`. `s.len()` counts bytes, so "é" is 2. |
| Text with many quotes, such as JSON | `r#"{"a":1}"#` |
| Adding a package | `blood pkg add NAME`. If it needs permission, it prints the exact line or flag to use. |

---

## Phase 0: set up

### 0.1 Run the project on your Mac (you)

- [x] Task done

**Goal:** know that the starting point works before changing anything.

1. Apple menu > About This Mac. You need an M1 chip or newer, and macOS 15 or later.
2. Run:

   ```sh
   xcode-select --install
   curl -fsSL https://blood-lang.org/install.sh | sh
   echo 'export PATH="$HOME/.blood/bin:$PATH"' >> ~/.zshrc
   source ~/.zshrc
   blood toolchain install 0.0.28
   ```

   If the first command says the tools are already installed, carry on.
3. In the project folder, run `blood check`, `blood test` and `blood run`.

**Done when:** `blood test` ends with `passed=8 failed=0 skipped=0 refused=0`.

**Commit:** tick the box, then `git commit -am "Confirm the project runs on macOS"`.

### 0.2 Update the instructions for Claude Code

- [x] Task done

**Goal:** `CLAUDE.md` agrees with this plan. It currently says lint must always pass, which isn't possible in phases 1 and 2.

**File:** `CLAUDE.md`

**Do:**
- Say that `docs/roadmap.md` is the source of truth for tasks, the task loop, the checks and commits.
- Replace the sentence that says a task is finished when check, test and lint pass with a link to "The checks" in this file.
- Keep the Blood links, the commands and the layer rules.

**Test:** read both files. No rule in one contradicts the other.

**Commit:** `Point CLAUDE.md to the build plan`

### 0.3 Test every push on GitHub

- [x] Task done

**Goal:** GitHub runs the checks on Mac and Linux for every push and pull request.

**File:** `.github/workflows/test.yml` (new)

**Do:** start from this:

```yaml
name: Test
on:
  push:
    branches: [main]
  pull_request:
permissions:
  contents: read
jobs:
  test:
    strategy:
      fail-fast: false
      matrix:
        os: [macos-15, ubuntu-24.04]
    runs-on: ${{ matrix.os }}
    steps:
      - uses: actions/checkout@v4
      - uses: anomalyco/blood/.github/actions/setup-blood@v0.0.28
      - run: blood check
      - run: blood test
```

**Rules:**
- Don't add `blood lint` yet. Task 3.5 adds it.
- Don't pass a `token` to `setup-blood`. This project doesn't need one.

**Test (you):** push, then open the Actions tab on GitHub. Both jobs should be green. This file hasn't been run on GitHub before, so if a job fails, paste its log into Claude Code.

**Commit:** `Run tests on GitHub for macOS and Linux`

---

## Phase 1: finish storage

All work is in `src/storage.blood` and `src/storage_tests.blood`.

### 1.1 Return the times of a note

- [x] Task done

**Goal:** every `Memory` includes when it was created and last changed.

**Do:**
- Add `pub created_at: str` and `pub updated_at: str` to `Memory`.
- Add both columns to **every** `SELECT` and `RETURNING` that fills a `Memory`.

**Rules:** times stay in UTC, in the form `YYYY-MM-DD HH:MM:SS`. The columns already exist, so don't change the tables.

**Tests:**
- A new note has a `created_at` of 19 characters.
- `created_at` equals `updated_at` on a new note.
- The existing test that compares a saved note with a found note still passes.

**Commit:** `Return created and updated times with each memory`

### 1.2 Report an unknown id

- [x] Task done

**Goal:** `update` and `forget` say whether they found the note. Today they do nothing and stay silent.

**Do:** change the signatures to:

```rust
pub fn update(id: i64, title: str, body: str) -> Option<Memory> needs { sql.Db } fails { sql.Error }
pub fn forget(id: i64) -> bool needs { sql.Db } fails { sql.Error }
```

- `update` adds `RETURNING` and uses `sql.returning_opt<Memory>`.
- `forget` returns whether `sql.exec` changed more than 0 rows.
- Fix the calls in `src/main.blood` and the tests with `let _ =` where the result isn't needed.

**Rules:** a forgotten note counts as unknown.

**Tests:**
- Updating id 99 in an empty database gives `.None`, and forgetting it gives `false`.
- Forgetting the same note twice gives `true`, then `false`.
- Updating a forgotten note gives `.None`.

**Commit:** `Report when a memory id does not exist`

### 1.3 List recent notes

- [x] Task done

**Goal:** the function behind the `list_memories` tool.

**Do:**

```rust
/// Returns recent memories, newest change first. `.None` means any project or any kind.
pub fn recent(project: Option<str>, kind: Option<str>, limit: i64) -> Vec<Memory> needs { sql.Db } fails { sql.Error }
```

Use one query for all four combinations: `(? IS NULL OR project = ?) AND (? IS NULL OR kind = ?)`. A small private helper turns `.None` into the SQL value `.Null`.

**Rules:** order by `updated_at DESC, id DESC`. The id settles ties, because notes saved in the same second have equal times. Leave out forgotten notes.

**Tests:**
- No filter returns everything, newest first.
- Filtering by project, and by project and kind together.
- A limit of 1 returns the newest note only.
- A forgotten note isn't listed.

**Commit:** `Add a list of recent memories`

### 1.4 Find a note by its title

- [x] Task done

**Goal:** the lookup that phase 2 needs to warn about duplicates.

**Do:**

```rust
/// Finds a memory with exactly this title in this project, ignoring upper and lower case.
pub fn find_title(title: str, project: str) -> Option<Memory> needs { sql.Db } fails { sql.Error }
```

Use `title = ? COLLATE NOCASE AND project = ?`, then `ORDER BY id LIMIT 1`.

**Rules:** leave out forgotten notes. `NOCASE` only covers English letters, so "É" and "é" count as different. That's fine for a warning; note it in the function's comment.

**Tests:**
- `opening HOURS` finds "Opening hours" in the same project.
- The same title in another project isn't found.
- A forgotten note isn't found.

**Commit:** `Find memories by title`

**Phase 1 is done when** `blood test` passes at least 12 tests, and lint warns only about `recent` and `find_title`.

---

## Phase 2: rules

All work is in `src/rules.blood` and `src/rules_tests.blood`, with `namespace memory.rules`. This layer decides what is valid. It has no SQL and doesn't know what MCP is.

Test each limit **exactly at the edge and one step past it**. That's where mistakes hide.

### 2.1 Check titles and bodies

- [x] Task done

**Goal:** a note always has a real title and body of a sensible size.

**Do:**

```rust
pub const MAX_TITLE_CHARS: u64 = 200
pub const MAX_BODY_CHARS: u64 = 10_000

/// A problem the caller can fix. `message` is safe to show to the AI app.
@derive(Eq, Show)
pub struct Rejected {
    pub message: str
}

/// A saved memory, plus the id of an older one with the same title in the same project.
@derive(Eq, Show)
pub struct Saved {
    pub memory: memory.storage.Memory
    pub same_title_as: Option<i64>
}

pub fn remember(entry: memory.storage.NewMemory) -> Saved needs { sql.Db } fails { Rejected, sql.Error }
```

- Trim spaces from both ends of the title, body and project before saving.
- Reject an empty title or body, and text over the limit.
- Return `.None` for `same_title_as` for now. Task 2.3 fills it in.

**Rules:** count characters, not bytes, or French and Arabic users get a shorter limit. Name the field and the limit in the message, such as `title is 201 characters, the limit is 200`.

**Tests:**
- A title of 200 "é" is saved. One more character is rejected.
- A body of 10,000 characters is saved. One more is rejected.
- A title of only spaces, and an empty body, are rejected.
- Nothing is saved after a rejection.
- Spaces around a title are removed.

**Commit:** `Reject empty or oversized memories`

### 2.2 Accept known kinds only

- [x] Task done

**Goal:** `kind` is `note`, `decision`, `preference` or `task`.

**Do:** add a private `check_kind` that uses `match`, and call it from `remember`.

**Rules:** exact lowercase only. The message lists the four allowed kinds.

**Tests:**
- Each of the four kinds is saved.
- `idea`, `Note` and an empty kind are rejected.

**Commit:** `Accept only the four memory kinds`

### 2.3 Warn about a repeated title

- [x] Task done

**Goal:** the AI app learns that a similar note exists, so it can update that one instead.

**Do:** in `remember`, call `memory.storage.find_title` **before** saving, and put the id in `same_title_as`.

**Rules:** this is a warning. The new note is still saved.

**Tests:**
- The first "Hours" has no warning.
- Then "hours" is saved and names the first note's id.
- The same title in another project has no warning.

**Commit:** `Warn when a title is already used in a project`

### 2.4 Limit how many results come back

- [ ] Task done

**Goal:** a search can't flood the chat.

**Do:**

```rust
pub const DEFAULT_LIMIT: i64 = 10
pub const MAX_LIMIT: i64 = 50

pub fn recall(query: str, limit: Option<i64>) -> Vec<memory.storage.Memory> needs { sql.Db } fails { Rejected, sql.Error }
pub fn recent(project: Option<str>, kind: Option<str>, limit: Option<i64>) -> Vec<memory.storage.Memory> needs { sql.Db } fails { Rejected, sql.Error }
```

**Rules:** reject a limit outside 1 to 50 instead of quietly changing it. Reject an empty query. Check `kind` in `recent` when it is given.

**Tests:**
- With 12 matching notes, no limit returns 10 and a limit of 50 returns 12.
- Limits of 1 and 50 work. Limits of 0, 51 and -1 are rejected.
- A query of spaces, and an unknown kind in `recent`, are rejected.

**Commit:** `Limit search and list results`

### 2.5 Update and forget with clear errors

- [ ] Task done

**Goal:** a wrong id gives a message the AI app can act on.

**Do:**

```rust
pub fn update(id: i64, title: str, body: str) -> memory.storage.Memory needs { sql.Db } fails { Rejected, sql.Error }
pub fn forget(id: i64) needs { sql.Db } fails { Rejected, sql.Error }
```

**Rules:** `update` uses the same title and body checks as `remember`. An unknown id fails with exactly `no memory with id 42`.

**Tests:**
- The exact message for an unknown id, from both functions.
- Updating with an empty body is rejected, and the old text is unchanged.

**Commit:** `Give clear errors for unknown memory ids`

**Phase 2 is done when** `blood test` passes at least 17 tests, and `src/rules.blood` contains no SQL. Check with:

```sh
grep -nE "SELECT|INSERT|UPDATE |DELETE" src/rules.blood
```

It should print nothing.

---

## Phase 3: MCP server

MCP is how an AI app calls tools: it sends one JSON message per line to the program's stdin and reads replies from stdout. Blood's `mcp` package handles the protocol. Read its [README for 0.0.28](https://github.com/anomalyco/blood/blob/v0.0.28/pkg/mcp/README.md) first, especially the minimal stdio example.

### 3.1 Add the MCP packages

- [ ] Task done

**Files:** `package.blood`, `package.lock`

**Do:**

```sh
blood pkg add mcp
blood pkg add mcp.stdio --caps Stdio
```

**Rules:** add only these two. `mcp.stdio` gets `.Stdio` and nothing else. If Blood asks for more access, stop and report it. Commit `package.lock` too.

**Test:** `blood check` and `blood test` still pass.

**Commit:** `Add the MCP packages`

### 3.2 Choose where the database lives

- [ ] Task done

**Goal:** notes are saved in a private folder, with a way to change the path.

**Files:** `src/main.blood`, `src/main_tests.blood` (new, `namespace memory`)

**Do:**

```rust
pub fn database_path() -> str needs { std.sys.Env, std.sys.Fs } fails { std.sys.IoError }
```

1. If `BLOOD_MEMORY_DB` is set and not empty, return it.
2. Otherwise use `.blood-memory/memory.db` inside `std.sys.home_dir()`.
3. Create the default folder if it's missing, with `std.sys.Fs.create_dir_mode(folder, 448)`.

**Rules:** 448 is `0700` in decimal: only you can open the folder. This matters because the database file itself is created readable by other users of the computer. Don't change permissions on a folder that already exists, and don't create folders for a custom path here.

**Tests:** use `provide { std.sys.MemFs, std.sys.Env.Test }`, and set variables with `std.sys.Env.TestControl.set("HOME", "/home/ada")`.
- `BLOOD_MEMORY_DB` wins.
- The default path is right, the folder is created, and a second call works.
- Without a home folder, it fails.

**Commit:** `Store the database in a private folder`

### 3.3 Describe the five tools

- [ ] Task done

**Goal:** an AI app can see what the tools do and what to send.

**Files:** `src/tools.blood`, `src/tools_tests.blood` (new, `namespace memory.tools`)

**Do:** write `pub fn catalog() -> mcp.Catalog fails { mcp.Error }`, using `mcp.Tool.new` and `mcp.Schema.parse`.

| Tool | Required | Optional | Annotations |
|---|---|---|---|
| `remember` | `title`, `body` | `kind`, `project` | writes, not destructive |
| `recall` | `query` | `limit` | read only |
| `list_memories` | | `project`, `kind`, `limit` | read only |
| `update_memory` | `id`, `title`, `body` | | writes, not destructive |
| `forget` | `id` | | destructive |

**Rules:**
- Descriptions are instructions to the AI, so make them short and exact. `remember` must say never to save passwords, keys or customer data. `forget` must say to use it only when the user asks.
- Every schema has `"additionalProperties": false`.
- The numbers in the schemas match the constants in `src/rules.blood`.

**Tests:** the catalog builds, and `catalog.tools()` holds exactly these five names.

**Commit:** `Describe the five MCP tools`

### 3.4 Run a tool call

- [ ] Task done

**Goal:** a tool call reaches the rules layer and comes back as readable text.

**Files:** `src/tools.blood`, `src/tools_tests.blood`

**Do:** write `pub fn handle(call: mcp.Tool.Call) -> mcp.Tool.Result needs { sql.Db } fails { sql.Error }`.

- Give each tool a private struct for its arguments, with `@derive(std.Json)` and `@std.Json(deny_unknown_fields)`. Read it with `call.decode<RecallArgs>()`.
- Match on `call.name`, and call `memory.rules`.
- Put the note's id in every result, because `update_memory` and `forget` need it. For example: `#1 Database choice (decision, project shop, updated 2026-12-30 21:02:32 UTC)`, then the body on the next line.
- With no results, answer `No memories found.`

**Rules:**
- `Rejected` and `std.json.Bad` become `mcp.Tool.Result.error(...)`, so the AI can read the message and try again. Use `bad.format()` for JSON errors.
- `sql.Error` isn't handled here. Pass it on with `_ => ?`; task 3.5 deals with it.

**Tests:** build an `mcp.Session`, feed it `initialize` (protocol `2025-11-25`), then `notifications/initialized`, then a `tools/call`. `Session.feed` returns a `.CallTool` event to pass to `handle`.
- Save, search, forget, list.
- A missing `body` gives an error that names `body`.
- An unknown argument gives an error.
- An unknown id gives `no memory with id 9`.
- A repeated title gives the warning with the older id.

**Commit:** `Connect the tools to the memory rules`

### 3.5 Run the server

- [ ] Task done

**Goal:** `src/main.blood` stops being a demo and becomes the server.

**Files:** `src/main.blood`, `.github/workflows/test.yml`

**Do:** `main` returns `u8`, and works in this order:

1. Get `database_path()`.
2. Provide `sql.sqlite.Open(path, .{})` and run `memory.storage.setup()`.
3. Create the `mcp.Session` with the name `blood-memory`, a `VERSION` constant and the catalog.
4. Loop with `runner.next(mut session)?`. For each `.CallTool(call)`, run `handle` and `session.reply_tool(call.id, move result)`.
5. Return 0 when the AI app closes the connection, or 1 after a startup error.

**Rules:**
- A `sql.Error` during a call must not stop the server. Log it to stderr with the tool's name but **not** its arguments, and answer `the memory database failed`.
- Remove the demo code.
- Add `- run: blood lint` to the GitHub workflow. The lint exception ends here.

**Test:** build it, then send it a real conversation. `BLOOD_MEMORY_DB` keeps the test away from your real notes:

```sh
blood build -o blood-memory
printf '%s\n' \
  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"test","version":"0"}}}' \
  '{"jsonrpc":"2.0","method":"notifications/initialized"}' \
  '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"remember","arguments":{"title":"Hello","body":"First note"}}}' \
  '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"recall","arguments":{"query":"hello"}}}' \
  | BLOOD_MEMORY_DB="$(mktemp -d)/test.db" ./blood-memory
```

You should see three lines of JSON. The second says `Saved as memory 1.` and the third contains `First note`. A path that can't be opened must print one clear line to stderr and exit with 1.

**Commit:** `Run blood-memory as an MCP server`

### 3.6 Update the docs

- [ ] Task done

**Files:** `README.md`, `docs/architecture.md`, `CLAUDE.md`

**Do:**
- README: change the tool statuses, the diagram colors, the project layout and "Try it", because `blood run` is no longer a demo.
- Architecture: remove "(planned)" from the tools and rules layers.
- `CLAUDE.md`: remove the mention of the demo.

**Rules:** describe only what works today. Keep the note that says you can't connect it to an AI app until task 5.1 is done.

**Test:** run every command in the README, and open every link.

**Commit:** `Update the docs for the MCP server`

**Phase 3 is done when** at least 22 tests pass, and `blood lint` prints `0 lint findings`.

---

## Phase 4: full test

So far the tests run inside Blood. These run the finished program from the outside, the way an AI app does.

**File:** `tests/e2e.py`. It uses only Python's standard library, which comes with Apple's command line tools. Run it with:

```sh
blood build -o blood-memory && python3 tests/e2e.py ./blood-memory
```

**Rules for all four tasks:**
- Every test gets its own temporary `HOME`, and removes `BLOOD_MEMORY_DB` from the environment. **It must never open your real notes.**
- Give every wait a time limit, so a stuck server fails the test instead of hanging.

### 4.1 Test a whole conversation

- [ ] Task done

**Do:** write a small `Server` class that starts the program, sends requests and reads replies. Then test: connect, list the tools, save, search, update, list, forget, search again, close.

**Tests:**
- Searching `reunion` finds "Réunion".
- After closing stdin, the exit code is 0, and nothing extra was written to stdout or stderr.

**Commit:** `Test a full conversation with the built program`

### 4.2 Test bad messages

- [ ] Task done

**Tests:** after **each** of these, the server still answers a normal request:

| Send | Expect |
|---|---|
| `{broken` | JSON-RPC error `-32700` |
| A tool that doesn't exist | JSON-RPC error `-32602` |
| `remember` without a body | A result with `isError: true` |
| `recall` with a limit of 999 | A result with `isError: true` |
| `it's 100% "done"` as a search | A normal reply |

**Commit:** `Test that bad messages do not stop the server`

### 4.3 Test a crash and a restart

- [ ] Task done

**Tests:**
- Save a note, kill the program with `SIGKILL` right after the reply, start it again, and find the note.
- `~/.blood-memory` in the temporary home has the permissions `0700`.

**Rules:** wait for the reply before killing it. The promise is that a note is safe once the program says it was saved.

**Commit:** `Test that memories survive a crash`

### 4.4 Test two apps at once

- [ ] Task done

**Goal:** Claude Desktop and Claude Code can both be open.

**Do:** start two servers on the same home folder. Save 20 notes from each, taking turns, then let each find the other's last note. Then add this to the GitHub workflow, after the lint step:

```yaml
      - run: blood build -o blood-memory
      - run: python3 tests/e2e.py ./blood-memory
```

**Test:** no save fails, and both GitHub jobs are green.

**Commit:** `Test two apps sharing one memory`

**Phase 4 is done when** one command runs all of this, and it passes three times in a row.

---

## Phase 5: connect and release

### 5.1 Connect Claude Code (you)

- [ ] Task done

1. Install the program in a fixed place:

   ```sh
   blood build -o blood-memory
   mkdir -p ~/.local/bin
   cp blood-memory ~/.local/bin/blood-memory
   ```

2. Add it to Claude Code for all your projects:

   ```sh
   claude mcp add --scope user --transport stdio blood-memory -- "$HOME/.local/bin/blood-memory"
   claude mcp list
   ```

3. Start a new Claude Code session and try it:
   - "Remember that I prefer short answers."
   - Open **another** session: "What do you remember about my preferences?"
   - "Forget that."

**Done when:** the second session finds the note, and the third request hides it.

If it doesn't connect, run `~/.local/bin/blood-memory` in Terminal. It should wait silently. Press Control-D to stop it.

**Commit:** ask Claude Code to add these steps to the README and remove the "can't connect" note: `Add setup steps for Claude Code`

### 5.2 Connect Claude Desktop (you)

- [ ] Task done

1. In the menu bar, open Claude > Settings > Developer > Edit Config.
2. Add this, with your own Mac username. If the file already has `mcpServers`, add only the `blood-memory` part inside it:

   ```json
   {
     "mcpServers": {
       "blood-memory": {
         "command": "/Users/YOUR_NAME/.local/bin/blood-memory"
       }
     }
   }
   ```

3. Quit Claude completely and open it again.

**Rules:** the path must be complete. `~` and `$HOME` may not work here.

**Done when:** Claude Desktop finds a note you saved from Claude Code. If it doesn't connect, look in `~/Library/Logs/Claude`.

**Commit:** `Add setup steps for Claude Desktop`

### 5.3 Check it before release

- [ ] Task done

**Do:** Claude Code reviews the whole project and reports before changing anything:

- [ ] No `.db` file, password or personal note anywhere in the history: `git log --all --stat`
- [ ] SQL only in `src/storage.blood`, and every value passed with `?`
- [ ] No note text in any log line
- [ ] No network permission (`.Net`) in `package.blood`
- [ ] The README's privacy section is still true
- [ ] A copy freshly downloaded from GitHub builds and passes everything, using only the README

**Commit:** one commit for each problem fixed. Then: `Finish the release check`

### 5.4 Release version 0.1.0 (you)

- [ ] Task done

1. Check that `VERSION` in `src/main.blood` and `version` in `package.blood` are both `0.1.0`.
2. Ask Claude Code to write `CHANGELOG.md`: what it does, known limits, and that Blood is pre-alpha.
3. Commit `Release 0.1.0`, push, and wait for the GitHub tests to pass.
4. Then run:

   ```sh
   git tag v0.1.0
   git push origin v0.1.0
   ```

5. On GitHub: Releases > Draft a new release > choose `v0.1.0` > paste the changelog > Publish.

**Rules:** ask people to build it from source, as the README explains. macOS may block a downloaded program that isn't signed with a paid Apple developer account, so leave a ready-made download for later.

**Done when:** someone else can go from the README to a saved note without your help.

---

## Later

Don't start these before 0.1.0 is released:

- Erase forgotten notes permanently
- Restore a forgotten note
- Export and import notes
- Search by meaning, not only by words
- A signed Mac download
- Sync between computers
