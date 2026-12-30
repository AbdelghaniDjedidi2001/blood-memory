# Instructions for Claude Code

blood-memory is a local MCP memory server written in Blood (`.blood` files). Read `docs/architecture.md` for the design.

`docs/roadmap.md` is the source of truth for the work: the tasks and their order, the task loop, the checks and the commit rules. Follow it. If this file and the roadmap disagree, the roadmap wins.

## Blood is new, so look things up

Blood is pre-alpha and probably differs from what you remember. Don't guess syntax or function names.

- `blood guide` for syntax, and `blood guide list` for all topics
- `blood guide std` for standard library signatures
- `blood pkg search <word>` before writing a helper, because it may exist
- `blood show --sig <name>` for an exact signature
- [Blood's skill for coding agents](https://github.com/anomalyco/blood/blob/v0.0.28/skills/blood/SKILL.md)
- [Minimal MCP server example](https://github.com/anomalyco/blood/blob/v0.0.28/pkg/mcp/README.md#minimal-stdio-example)

The project is pinned to Blood 0.0.28 in `package.blood`. Read docs from the `v0.0.28` tag, not the `dev` branch. If the version is missing, ask the user to run `blood toolchain install 0.0.28`.

## Commands

```sh
blood check   # compile without building
blood test    # run the tests
blood lint    # style and dead code
blood run     # start the MCP server (it waits for messages on stdin)
```

A task is finished when it passes [the checks in the roadmap](docs/roadmap.md#the-checks), including its lint exception for phases 1 and 2. Don't silence a lint warning without explaining why.

## Rules

- Keep the layers separate: tools call rules, rules call storage. SQL belongs only in `src/storage.blood`.
- Pass values to SQL with `?`. Never build SQL from user text.
- Never print to stdout from the server except through the MCP library. Logs go to stderr.
- Don't add network access.
- Put tests beside the code, in `<file>_tests.blood`. Use `sql.sqlite.Memory` unless the test is about files.
- Never commit a `.db` file.
- When you finish a roadmap task, tick it and commit as the roadmap says. If the design changed, update `docs/architecture.md` and the README too.

## Known traps

- Adding a package may need extra permissions. `blood pkg add` prints the exact `Grant` lines to paste into `package.blood`.
- To print errors of several types, write one `catch` arm for each type.
- Full-text search does not support the `prefix=` index option in this version.
