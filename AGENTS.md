# Magic Shell (Blood)

Natural language to terminal commands, implemented in Blood 0.0.24. See `README.md` for usage.

## Commands

- `blood check` — whole-package type/effect check.
- `blood test` — all Blood tests (`src/blood/*.blood` inline tests; 0.0.24 exits 2 on zero matches).
- `blood lint` — lint/advice pass.
- `blood run` / `blood run magic_shell_tui.main` — run CLI or TUI from source.
- `python3 benchmarks/bench.py` — build the last TypeScript/Bun release from git commit `bfdc935` in a temp dir, compare it with the Blood CLI, and update `benchmarks/results.json`.
- `make build` (or `bun run build`) — builds `dist/msh` (`magic_shell.main`) and `dist/mshell` (`magic_shell_tui.main`).
- `make install` — builds and installs both binaries to `$(HOME)/.local/bin` (override with `PREFIX`).
- `make npm-stage` — builds and stages the host platform's binaries into `npm/native/<platform>/`; then `npm pack ./npm` tests the wrapper package locally.

## Layout

- `package.blood` — name `magic-shell`, entry `magic_shell.main`, deps `regex`, `http`, `tui`, FFI + grants. `package.lock` is committed.
- `src/blood/*.blood` — all share namespace `magic_shell` (no imports; qualified package names only). `tui.blood` uses `magic_shell_tui` and calls `magic_shell.*`.
- `npm/` — `@austinthesing/magic-shell@1.3.1` native wrapper package. `bin/msh` and `bin/mshell` are POSIX launchers that resolve `native/<platform>/`; the package has no install scripts or JavaScript runtime. `.github/workflows/ci.yml` calls reusable `.github/workflows/release.yml` on `v*` tags (the `ci.yml` caller identity is required by the npm OIDC trusted publisher); it builds `darwin-arm64`, `linux-x64` and `linux-arm64`, stages binaries into `npm/native/`, and publishes. `make npm-stage` stages the host platform for local `npm pack ./npm` testing.
- `benchmarks/` — `bench.py` compares the Blood CLI with the retired TypeScript/Bun CLI from git history and writes `results.json`.
- Product page, docs, migration guide and benchmarks live in the sibling `dxd-2026` site at `/tools/magic-shell/`; this repo no longer contains the standalone website.

## Ownership and constraints

- Provider definitions, model catalog, and API routes belong in `src/blood/types.blood`, `src/blood/models.blood`, and `src/blood/api.blood`. Do not hard-code partial provider lists in other code or docs.
- Preserve command-safety behavior in `src/blood/safety.blood` and both confirmation flows: CLI `-x` refuses dangerous commands; TUI shows the Enter/e/c/Esc confirmation panel and always runs critical/dangerous policy through `analyze_command`.
- Keep API keys out of logs and error messages. Preserve API key resolution order (env → keychain → config fallback) and keychain timeouts (`src/blood/keychain.blood`, `src/blood/config.blood`).
- Preserve package-install updater behavior (`MAGIC_SHELL_INSTALL_CHANNEL=package`): never pull/rebuild the source checkout, print npm/Bun/pnpm update instructions instead, and disable auto-update. Keep source-install updates unchanged when the variable is absent.
- Preserve cross-platform shell detection/hints in `src/blood/shell.blood`; command execution uses `std.sys.shell_command` and TUI `cd` is tracked in `TuiState.cwd` without mutating process cwd.
- The native build must not invoke `npm install`/`bun add` or any package-manager update path; updates are `git pull && make build && make install`.
- Blood pitfalls: no `let mut`, no `const` inside functions, failures require `?`, `needs` before `fails`, struct fields with `str` cannot derive `Copy`, loop elements are borrowed (`.clone()` before `push`), and generic packages require concrete types at call sites.
- Run `blood check`, `blood test`, and `blood lint` after edits. Build both binaries for runtime changes.
