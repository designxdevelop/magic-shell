# Magic Shell

Magic Shell turns plain English into shell commands. `msh` is the one-shot CLI; `mshell` is the interactive full-screen TUI with command palette, model/provider/theme pickers, safety confirmation, and history.

This package ships prebuilt native [Blood](https://blood-lang.org/) binaries behind a small launcher. You do not need Blood, Clang, or Node at runtime.

## Install

```sh
npm install -g @austinthesing/magic-shell
# or
bun add -g @austinthesing/magic-shell
# or
pnpm add -g @austinthesing/magic-shell
```

Supported platforms: macOS 15+ arm64, Linux x64, and Linux arm64. The launcher exits with a clear message on unsupported platforms.

Then run:

```sh
msh --version
msh --setup
msh "list all javascript files"
mshell
```

Your existing `~/.magic-shell/config.json`, history and API keys work with the native build.

## Updates

Package-manager installs are managed by npm, Bun, or pnpm. The launcher marks the native binaries as a package install, so `msh --check-update` and TUI `/update` print the package-manager update command instead of pulling the source checkout, and source auto-update is disabled. Update with:

```sh
npm install -g @austinthesing/magic-shell@latest
# or
bun add -g @austinthesing/magic-shell@latest
# or
pnpm add -g @austinthesing/magic-shell@latest
```

## Build from source

To build and install both binaries from source, follow the repository README: <https://github.com/designxdevelop/magic-shell#build-and-run>.

## Package history

The TypeScript/Bun implementation was retired after `1.2.9`. Version `1.3.0` was a migration notice prepared in the repository but not published to npm. Version `1.3.1` is the first native wrapper release on npm; `1.3.1` and later ship the native Blood binaries through this launcher.
