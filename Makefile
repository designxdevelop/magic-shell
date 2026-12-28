BLOOD ?= blood
PREFIX ?= $(HOME)/.local
NPM_DIR ?= npm

.PHONY: build install test check lint dev dev-tui clean npm-stage

build:
	mkdir -p dist
	$(BLOOD) build -o dist/msh
	$(BLOOD) build magic_shell_tui.main -o dist/mshell

install: build
	install -d "$(PREFIX)/bin"
	install -m 0755 dist/msh "$(PREFIX)/bin/msh"
	install -m 0755 dist/mshell "$(PREFIX)/bin/mshell"

test:
	$(BLOOD) test

check:
	$(BLOOD) check

lint:
	$(BLOOD) lint

dev:
	$(BLOOD) run

dev-tui:
	$(BLOOD) run magic_shell_tui.main

npm-stage: build
	@case "$$(uname -s):$$(uname -m)" in \
		Darwin:arm64) platform=darwin-arm64 ;; \
		Linux:x86_64|Linux:amd64) platform=linux-x64 ;; \
		Linux:aarch64|Linux:arm64) platform=linux-arm64 ;; \
		*) echo "npm-stage: unsupported platform $$(uname -s) $$(uname -m)" >&2; exit 1 ;; \
	esac; \
	install -d "$(NPM_DIR)/native/$$platform"; \
	install -m 0755 dist/msh "$(NPM_DIR)/native/$$platform/msh"; \
	install -m 0755 dist/mshell "$(NPM_DIR)/native/$$platform/mshell"; \
	echo "Staged $$platform binaries in $(NPM_DIR)/native/$$platform"

clean:
	rm -rf dist .blood
