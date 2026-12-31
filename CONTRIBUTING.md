# Contributing

Thanks for helping. You don't need to know Blood to report a bug, suggest an idea or improve the docs.

## Report a bug

Open an issue with what you did, what you expected and what happened. Add your operating system and the output of `blood --version`. Remove anything private from notes you paste.

## Change the code

1. Follow [Try it](README.md#try-it) to set up Blood.
2. Pick a task from the [roadmap](docs/roadmap.md). For anything bigger, open an issue first.
3. Read [the architecture](docs/architecture.md) to see where your change belongs.
4. Make the change and add a test.
5. Check that these all pass:

   ```sh
   blood check
   blood test
   blood lint
   blood build -o blood-memory && python3 tests/e2e.py ./blood-memory
   ```

6. Open a pull request that says what changed and why.

AI coding tools are welcome. Please read and test what they write before you send it.
