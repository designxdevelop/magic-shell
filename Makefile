BLOOD ?= blood
PREFIX ?= $(HOME)/.local

.PHONY: build install test check lint dev dev-tui clean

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

clean:
	rm -rf dist .blood
