#!/usr/bin/env node
/** Migration notice for the retired TypeScript npm package. */

const VERSION = '1.3.0';
const GUIDE = 'https://designxdevelop.com/tools/magic-shell/#migrate';

function noticeLines(command) {
  const heading = command === 'mshell'
    ? 'The mshell TUI now ships in the native Blood build.'
    : 'The msh CLI now ships in the native Blood build.';
  return [
    'Magic Shell is now a native Blood CLI.',
    '',
    heading,
    `The npm package (@austinthesing/magic-shell) is retired. This final release (v${VERSION}) only shows this migration notice.`,
    '',
    'Your ~/.magic-shell/config.json, history and API keys are preserved and work with the native build.',
    '',
    'Migrate in three steps:',
    '',
    '1. Remove the old npm package',
    '   npm uninstall -g @austinthesing/magic-shell',
    '   bun remove -g @austinthesing/magic-shell',
    '   pnpm remove -g @austinthesing/magic-shell',
    '',
    '2. Install Blood 0.0.24',
    '   curl -fsSLO https://github.com/anomalyco/blood/raw/HEAD/tools/install/install.sh',
    '   sh install.sh',
    '   export PATH="$HOME/.blood/bin:$PATH"',
    '',
    '3. Build and install the native binaries',
    '   git clone https://github.com/designxdevelop/magic-shell.git',
    '   cd magic-shell',
    '   blood pkg fetch',
    '   make build && make install',
    '',
    'Already have the repository? Run: git pull && make build && make install',
    '',
    'Then verify with `msh --version` and connect a model with `msh --setup` (or run `mshell`).',
    'Why migrate: native binaries start 8–16× faster, use no JavaScript runtime, and keep the same providers, 176 models, safety levels, themes and config.',
    '',
    `Migration guide: ${GUIDE}`,
  ];
}

export function printNotice(command = 'msh') {
  console.log(noticeLines(command).join('\n'));
}

export function runCli(command, argv = process.argv.slice(2)) {
  const wantsVersion = argv.includes('--version') || argv.includes('-v');
  const wantsHelp = argv.includes('--help') || argv.includes('-h');
  if (wantsVersion) {
    console.log(`magic-shell v${VERSION} (npm package retired)`);
    console.log();
    printNotice(command);
    return 0;
  }
  printNotice(command);
  return wantsHelp ? 0 : 1;
}
