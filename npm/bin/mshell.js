#!/usr/bin/env node
import { runCli } from './migration.js';

process.exitCode = runCli('mshell');
