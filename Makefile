BLOOD ?= blood

.PHONY: build test check lint dev dev-tui clean

build:
	mkdir -p dist
	$(BLOOD) build -o dist/msh
	$(BLOOD) build magic_shell_tui.main -o dist/mshell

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
