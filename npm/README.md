# Magic Shell is now a native Blood CLI

This npm package (`@austinthesing/magic-shell`) is retired. Version `1.3.0` is the final npm release and only shows a migration notice.

The TypeScript/Bun implementation has been replaced by native [Blood](https://blood-lang.org/) binaries: `msh` for one-shot commands and `mshell` for the full-screen TUI. Startup and local commands are 8–16× faster, and your existing `~/.magic-shell/config.json`, history and API keys work with the native build.

## Migrate

1. Remove the old global package:

```sh
npm uninstall -g @austinthesing/magic-shell
# or
bun remove -g @austinthesing/magic-shell
# or
pnpm remove -g @austinthesing/magic-shell
```

2. Install Blood 0.0.24:

```sh
curl -fsSLO https://github.com/anomalyco/blood/raw/HEAD/tools/install/install.sh
sh install.sh
export PATH="$HOME/.blood/bin:$PATH"
```

3. Build and install Magic Shell:

```sh
git clone https://github.com/designxdevelop/magic-shell.git
cd magic-shell
blood pkg fetch
make build && make install
```

`make install` copies `msh` and `mshell` to `~/.local/bin` (override with `PREFIX=/some/prefix`). If you already have the repository, run `git pull && make build && make install`.

4. Verify and configure:

```sh
msh --version
msh --setup
mshell
```

Full guide: <https://designxdevelop.com/tools/magic-shell/#migrate>

## Development notice

Future releases are built from the Blood source in the repository. There is no JavaScript runtime package anymore. The last TypeScript release was `1.2.9`.
