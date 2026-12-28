# Magic Shell (Blood)

> Natural language to terminal commands, implemented in [Blood](https://blood-lang.org/).

Magic Shell turns plain English into shell commands. `msh` is the one-shot CLI; `mshell` is the interactive full-screen TUI with command palette, model/provider/theme pickers, safety confirmation, and history.

The previous TypeScript/Bun release is retired. The npm package (`@austinthesing/magic-shell`, under `npm/`) now ships prebuilt native Blood binaries behind a thin launcher, so it installs through npm, Bun, pnpm or Yarn without a JavaScript runtime or Blood toolchain. The migration notice was prepared as `1.3.0` (not published to npm); `1.3.1` and later are the native wrapper package.

- **Product page, docs and benchmarks:** <https://designxdevelop.com/tools/magic-shell/>
- **Docs on the product page:** <https://designxdevelop.com/tools/magic-shell/#docs>
- **Migration guide for npm/Bun/pnpm users:** <https://designxdevelop.com/tools/magic-shell/#migrate>

The standalone site now lives in the [dxd-2026 repository](https://github.com/designxdevelop/dxd-2026) under `/tools/magic-shell/`. Benchmark: the Blood CLI is 8–16× faster to start, 5–6× faster for translation and dry-run, and about 3× faster for translate-and-run than the previous TypeScript/Bun release (`benchmarks/results.json`).

Magic Shell is built with [Blood](https://blood-lang.org/), an independent, blazing fast native language. It uses Blood rather than a language we created. See the [Blood repository](https://github.com/anomalyco/blood) for platform support.

## Install from npm, Bun or pnpm

```sh
npm install -g @austinthesing/magic-shell
# or
bun add -g @austinthesing/magic-shell
# or
pnpm add -g @austinthesing/magic-shell
```

The package includes native binaries for macOS 15+ arm64, Linux x64 and Linux arm64. Package installs are managed by the package manager: `msh --check-update` and TUI `/update` print the package-manager update command, and source auto-update is disabled.

## Requirements for source builds

- Blood installed from <https://github.com/anomalyco/blood> (`~/.blood/bin/blood`; tested with `0.0.24`)
- Xcode Command Line Tools on macOS 15+ arm64, or Clang 16+ on supported Linux
- `package.lock` pins the Blood packages (`regex`, `http`, `tui`, and their grants)

If Blood is not installed yet:

```bash
curl -fsSLO https://github.com/anomalyco/blood/raw/HEAD/tools/install/install.sh
sh install.sh
export PATH="$HOME/.blood/bin:$PATH"
blood --version
```

## Build and run

```bash
blood pkg fetch          # restore pinned dependencies (already cached locally if present)
make build               # or: bun run build
make install             # copies msh and mshell to ~/.local/bin
msh --version
mshell
```

`make build` (or `bun run build`) produces:

- `dist/msh` — CLI (`magic_shell.main`)
- `dist/mshell` — interactive TUI (`magic_shell_tui.main`)

`make install` installs both binaries to `$(HOME)/.local/bin` by default. Override the destination with `make install PREFIX=/some/prefix`. Your `~/.magic-shell/config.json`, history and API keys are reused by the native build.

To stage the host platform binaries into the npm package for a local tarball test:

```bash
make npm-stage
npm pack ./npm
```

Release tags run CI, which calls `.github/workflows/release.yml` to build all three platforms, assemble them into `npm/`, publish through npm trusted publishing, and smoke-test clean npm and Bun installs.

During development:

```bash
blood run                         # CLI with arguments: blood run -- --version
blood run magic_shell_tui.main    # TUI
blood check                       # whole package
blood test                        # all Blood tests
blood lint
```

Optional `make` targets: `make test`, `make check`, `make lint`, `make dev`, `make dev-tui`.

## Quick start

```bash
msh --setup
msh "list all javascript files"
mshell
```

API keys can also come from the environment (highest priority):

```bash
export OPENCODE_ZEN_API_KEY="your-key-here"
export OPENROUTER_API_KEY="your-key-here"
```

Keys are resolved in this order: environment → system keychain → `~/.magic-shell/config.json` fallback.

## CLI usage

```bash
msh "list all javascript files"   # print the translated command
msh -x "show disk usage"          # translate and execute (refuses dangerous commands)
msh -n "delete all node_modules"  # dry run with safety analysis
msh -r "run the dev server"       # include project context for one query
```

| Command | Description |
| --- | --- |
| `msh <query>` | Translate a query to a shell command and print it |
| `msh -x <query>` | Translate and execute; dangerous commands are refused |
| `msh -n <query>` | Dry run with safety analysis |
| `msh -r <query>` | Include project context (`package.json` scripts, Makefile targets, etc.) |
| `msh --setup` | Configure provider and API key |
| `msh --models` | List models per provider (sorted by cost then category) |
| `msh --model <id>` | Set default model (built-in or custom) |
| `msh --provider <name>` | Set provider: `opencode-zen`, `openrouter`, `vercel-ai-gateway`, `cloudflare-ai-gateway`, `workers-ai` |
| `msh --add-model` | Add a custom OpenAI-compatible model (LM Studio, Ollama, etc.) |
| `msh --list-custom` / `--remove-model <id>` | Manage custom models |
| `msh --themes` / `--theme <name>` | List or set CLI color themes |
| `msh --safety <strict\|moderate\|relaxed>` | Set safety level (default `moderate`) |
| `msh --thinking <off\|low\|medium\|high>` | Set reasoning level (default `low`) |
| `msh --repo-context` / `--no-repo-context` | Toggle project context (default off) |
| `msh --check-update` | Source installs: check GitHub `main`, then pull or clone into `~/.magic-shell/source`, rebuild and reinstall. Package installs: print the npm/Bun/pnpm update command |
| `msh --auto-update` / `--no-auto-update` | Toggle automatic source updates (unavailable for package-manager installs) |
| `msh --no-update-check` / `--enable-update-check` | Toggle the daily cached update check and startup banner |
| `msh --version` / `--help` | Version (`1.3.1`) or full help |

`msh` never runs shell commands without `-x`, and `-x` exits `1` without executing when the safety analyzer marks the command dangerous at its level. Translated commands are cleaned of code fences, wrapping backticks, and `Command:`/`Shell:` prefixes.

## Interactive TUI

```bash
mshell
```

The TUI is built with Blood's `tui` package: a full-screen transcript, status bar, prompt, and keyboard-driven panels.

- **Prompt:** type a request and press Enter. Slash commands start with `/`; `!cmd` runs a direct shell command. Common direct commands (`ls`, `pwd`, `git`, `cd`, `npm`, `bun`, …) bypass the model.
- **Safety:** dangerous model-translated commands show a confirmation panel: `Enter` runs, `e` loads the command into the prompt, `c` prints it for copying, `Esc` cancels. Safe commands run immediately unless dry-run is on.
- **Output:** `o` with an empty prompt expands/collapses the latest result preview.
- **Panels:** selectors filter as you type; `Up`/`Down` move, `Enter` selects, `Esc` closes.

| Shortcut | Action |
| --- | --- |
| `Ctrl+P` | Command palette |
| `/` | Slash-command suggestions |
| `Ctrl+X M` | Model picker |
| `Ctrl+X T` | Theme picker |
| `Ctrl+Y` | Safety level picker |
| `Ctrl+T` | Thinking level picker |
| `Ctrl+X Q`, `Ctrl+D` | Exit |
| `Esc` / `Ctrl+C` | Close panel, cancel confirmation/edit, clear prompt, then exit on `Ctrl+C` |

Slash commands: `/help`, `/models` or `/model`, `/providers` or `/provider`, `/themes` or `/theme`, `/safety`, `/thinking` or `/think`, `/dry`, `/repo`, `/config`, `/history`, `/update`, `/auto-update`, `/clear`, `/exit`/`/quit`. Legacy `!help`, `!model`, `!dry`, etc. are accepted as slash aliases.

## Providers and models

Supported providers and request formats:

| Provider | Endpoint / format |
| --- | --- |
| OpenCode Zen | `https://opencode.ai/zen/v1`: OpenAI-compatible chat, OpenAI Responses, Anthropic Messages, and Gemini `generateContent` routes by model metadata |
| OpenRouter | `https://openrouter.ai/api/v1/chat/completions` |
| Vercel AI Gateway | `https://ai-gateway.vercel.sh/v1/chat/completions` |
| Cloudflare AI Gateway | `https://gateway.ai.cloudflare.com/v1/<account>/<gateway>/compat/chat/completions` with `cf-aig-authorization` |
| Cloudflare Workers AI | `https://api.cloudflare.com/client/v4/accounts/<account>/ai/v1/chat/completions` |
| Custom | `<baseUrl>/chat/completions` (OpenAI-compatible; localhost HTTP is allowed) |

The catalog in `src/blood/models.blood` ports all 176 configured models from the TypeScript implementation: OpenCode Zen (34), OpenRouter (59), Vercel AI Gateway (43), Cloudflare AI Gateway (27), and Workers AI (13). Defaults: provider `opencode-zen`, model `deepseek-v4-flash-free`, thinking `low`, safety `moderate`.

Environment variables:

| Variable | Use |
| --- | --- |
| `OPENCODE_ZEN_API_KEY` | OpenCode Zen |
| `OPENROUTER_API_KEY` | OpenRouter |
| `AI_GATEWAY_API_KEY` / `VERCEL_AI_GATEWAY_API_KEY` | Vercel AI Gateway |
| `CLOUDFLARE_AI_GATEWAY_API_KEY` / `CF_AIG_TOKEN` | Cloudflare AI Gateway |
| `CLOUDFLARE_API_TOKEN` / `CLOUDFLARE_API_KEY` | Workers AI |
| `CLOUDFLARE_ACCOUNT_ID` / `CF_ACCOUNT_ID` | Cloudflare account |
| `CLOUDFLARE_AI_GATEWAY_ID` / `CF_AIG_GATEWAY_ID` | Cloudflare gateway (default `default`) |

## Safety

`src/blood/safety.blood` ports the regex pattern tiers and policy from the TypeScript implementation:

- **Critical:** `rm -rf /` / `~` / `/*`, `--no-preserve-root`, disk overwrites, `mkfs.`, fork bombs, `chmod -R 777 /`, `curl|sh`, `wget|sh`
- **High:** `rm -r/-f`, `sudo rm`, writes under `/etc`, recursive `chmod`/`chown`, `kill -9 -1`, `killall`, `pkill`, `shutdown`, `reboot`, stopping services
- **Medium:** `sudo`, `rm`, `mv` to absolute paths, recursive `cp`, `chmod`/`chown`, package removals, force-push, hard reset, docker cleanup
- **Low:** `git checkout`, `git stash`, package installs
- **Blocked substrings** in `blockedCommands` are always critical.

Levels: `strict` flags any match; `moderate` flags high/critical; `relaxed` flags critical only. Non-critical patterns listed in `confirmedDangerousPatterns` are downgraded. Reason text and `#RRGGBB` severity colors match the original.

## Config and history

Stored in `~/.magic-shell/`:

- `config.json` — provider, model, API key fallbacks, thinking/safety, theme, repo context, custom models
- `history.json` — latest 100 TUI commands with inputs, outputs (truncated to 500 chars), and timestamps

Existing TypeScript-era config files decode directly (empty-string API key fields, camelCase keys, unknown fields ignored). Invalid/stale model IDs fall back to the provider default and are written back.

## Project layout

| Path | Contents |
| --- | --- |
| `package.blood`, `package.lock`, `blood-lint.json` | Blood manifest, dependencies, grants, pinned lockfile, lint policy |
| `src/blood/types.blood` | Shared enums/structs and JSON config types |
| `src/blood/models.blood` | 176-model catalog and helpers |
| `src/blood/safety.blood` | Regex safety analysis (`pkg/regex`) |
| `src/blood/shell.blood` | Shell/platform/terminal detection and syntax hints |
| `src/blood/repo_context.blood` | `package.json`, Makefile, Cargo, Python, Go, Docker, Git detection |
| `src/blood/config.blood` | Config/history/custom-model persistence and API-key resolution |
| `src/blood/keychain.blood` | macOS Keychain / Linux `secret-tool` helpers |
| `src/blood/api.blood` | System prompt, command cleaning, provider HTTP clients, response parsing |
| `src/blood/theme.blood` | 8 themes and 24-bit ANSI palettes |
| `src/blood/cli.blood` | `msh` flag dispatch, setup, execution, `main` |
| `src/blood/update.blood` | Update checks, 24h cache, source auto-update clone/pull/rebuild, package-install guard |
| `src/blood/tui.blood` | `mshell` full-screen TUI and headless tests |
| `npm/` | Native npm wrapper package (`bin/` launchers, `native/<platform>/` binaries) and release workflow |
| `benchmarks/bench.py` | Reproducible Blood vs last TypeScript release benchmark (startup and local end-to-end) |
| `benchmarks/results.json` | Latest benchmark results shown on the dxd-2026 product page |

All Blood files share the package namespace `magic_shell`; the TUI lives in `magic_shell_tui`.

## Parity and remaining notes

The remaining checklist from the Blood conversion is closed: live TUI theme recoloring, clipboard copy, and async TUI translation/execution with an animated spinner.

- **HTTPS** uses Blood's `pkg/http` package. See the [Blood repository](https://github.com/anomalyco/blood) for platform support.
- **Keychain:** macOS uses `security` with a 3-second timeout; if the system keychain is unavailable, locked, or prompts, keys fall back to config automatically. Linux reads/deletes via `secret-tool` and falls back to config for writes (legacy `secret-tool` store needs stdin). Windows falls back to config. A failing keychain never hangs setup for more than 3 seconds.
- **Updates:** the native build checks `package.blood` on GitHub `main` once a day (config `checkForUpdates`, default `true`). For source installs, `msh --check-update` or TUI `/update` pulls or clones into `~/.magic-shell/source`, rebuilds and installs to the same prefix. Set `autoUpdate` to `true` or run `msh --auto-update` to install new versions automatically; `msh --no-auto-update` keeps manual updates. The npm/Bun/pnpm launcher sets `MAGIC_SHELL_INSTALL_CHANNEL=package`; in that mode source pulls are refused, `--check-update` and `/update` print the package-manager update command, and `--auto-update` is disabled. The native release version is `1.3.1`, which sorts after the migration-notice version (`1.3.0`) and the last published TypeScript release (`1.2.9`).
- **TUI slash suggestions** are display-only; type the full command and press Enter. Legacy `!` aliases (`!help`, `!model`, `!dry`, …) run the matching slash action, and other `!cmd` text runs directly in the shell.
- **Google Zen route** uses `https://opencode.ai/zen/v1/models/<model>:generateContent`; the legacy AI SDK construction appeared to duplicate the model path. No current catalog model uses this route.
- **Docs** are no longer built from `website/` in this repository. They live in dxd-2026 inline at `/tools/magic-shell/#docs` (individual `/docs/...` URLs still resolve).
- No API key prefixes or prompt contents are logged, even if `DEBUG_API=1` is set.

## License

MIT. Original TypeScript implementation and Blood port by [Austin Thesing](https://github.com/austin-thesing), a [Design X Develop LLC](https://designxdevelop.com) project.
