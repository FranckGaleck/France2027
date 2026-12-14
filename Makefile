.PHONY: help install check test lint valider data data-check perf robots agents-stats wasm py dev e2e licences licences-rust licences-npm licences-python check-commits i18n i18n-squelette test-sans-web worktree-init

UV ?= uv
# Machine à mémoire limitée (WSL2 ~6 Go) : limiter la compilation Rust en parallèle.
export CARGO_BUILD_JOBS ?= 4
PY := $(UV) run python
# Dossiers Python présents (ruff n'échoue pas sur un dossier absent, mais on garde des commandes lisibles).
DOSSIERS_PY := $(wildcard tools tests pipeline validation calibrage playtest perf)
# wasm-bindgen-cli est épinglé à la version de la dépendance wasm-bindgen (ADR 0003, D13).
WASM_ENTREE := engine/target/wasm32-unknown-unknown/release/f27_wasm.wasm
WASM_SORTIE := web/src/moteur/pkg

help: ## Liste des commandes
	@grep -E '^[a-z-]+:.*##' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-14s %s\n", $$1, $$2}'

install: ## Installe les dépendances Python
	$(UV) sync

check: ## Vérifications rapides : registres, traçabilité, catalogues i18n, tests des outils
	$(PY) tools/check_params.py
	$(PY) tools/check_sources.py
	$(PY) tools/check_tracabilite.py
	$(PY) tools/check_criteres.py
	$(PY) tools/check_i18n.py
	$(PY) tools/check_aveuglement.py
	$(UV) run pytest tests/tools
	$(UV) run pytest tests/pipeline/test_params_a_jour.py

i18n: ## Génère libellés fr des paramètres, types des clés (cles.gen.ts), catalogues compilés (build/i18n) et pseudo-langue xx
	$(PY) tools/i18n_generer.py

i18n-squelette: ## Ajoute dans les langues autres que fr les clés absentes, avec null (à traduire)
	$(PY) tools/i18n_generer.py --squelette

check-commits: ## Messages de commit de la branche (type(portée): description) depuis BASE (main par défaut)
	$(PY) tools/check_commits.py $(or $(BASE),main) HEAD

test: check ## Tous les tests disponibles (sans réseau)
	@if [ -f engine/Cargo.toml ]; then cd engine && cargo test; fi
	@$(MAKE) --no-print-directory py
	F2027_EXIGER_MOTEUR=1 $(UV) run --no-sync pytest
	@if [ -f web/package.json ] && [ -z "$(SANS_WEB)" ]; then $(MAKE) --no-print-directory wasm && cd web && F2027_EXIGER_MOTEUR=1 npm test --silent; elif [ -n "$(SANS_WEB)" ]; then echo "SANS_WEB : tests web ignorés (réservé aux tâches qui ne touchent pas web/ ; la CI les lance)"; fi

test-sans-web: ## make test sans les tests web (agents qui ne touchent pas web/) ; équivaut à make test SANS_WEB=1
	@$(MAKE) --no-print-directory test SANS_WEB=1

worktree-init: ## Prépare un worktree en réutilisant npm, cargo, WASM, module Python et caches de données du dépôt principal
	@tools/worktree_init.sh

lint: ## Linters disponibles
	$(UV) run ruff check $(DOSSIERS_PY)
	$(UV) run ruff format --check $(DOSSIERS_PY)
	@if [ -f engine/Cargo.toml ]; then \
		cd engine && cargo fmt --check \
		&& cargo clippy --workspace --all-targets -- -D warnings \
		&& cargo clippy -p f27-wasm --target wasm32-unknown-unknown -- -D warnings; \
	fi
	@if [ -f web/package.json ]; then cd web && npm run lint --silent; fi

valider: ## Suite de validation économique ; VALIDER_ARGS=--cloture : tout épisode bloquant
	@$(MAKE) --no-print-directory py
	OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 $(UV) run --no-sync python -m validation.runner $(VALIDER_ARGS)

data: ## Pipeline de données
	@if [ -d pipeline ]; then $(PY) -m pipeline all; else echo "Pipeline à créer au J0."; fi

data-check: ## Contrôles des données produites
	@if [ -d pipeline ]; then $(PY) -m pipeline check; else echo "Pipeline à créer au J0."; fi

perf: ## Mesures du budget de performance
	@if [ -f perf/mesurer.py ]; then $(PY) perf/mesurer.py; else echo "Harnais de performance à créer au J0."; fi

robots: ## Campagne de robots joueurs
	@if [ -f playtest/campagne.py ]; then $(PY) -m playtest.campagne; else echo "Robots à créer au J1."; fi

wasm: ## Compile le moteur en WebAssembly (cargo puis wasm-bindgen, jamais --workspace avec wasm32)
	@if [ -f engine/Cargo.toml ]; then \
		cd engine && cargo build -p f27-wasm --target wasm32-unknown-unknown --release \
		&& cd .. && wasm-bindgen --target web --out-dir $(WASM_SORTIE) --out-name moteur $(WASM_ENTREE); \
	else echo "Moteur à créer au J0."; fi

py: ## Compile et installe le module Python du moteur (maturin develop)
	@if [ -f engine/Cargo.toml ]; then $(UV) run maturin develop --release -m engine/crates/py/Cargo.toml; fi

dev: wasm ## Serveur de développement de l'interface (wasm puis vite)
	cd web && npm run dev

# Deux suites e2e locales en parallèle : F2027_PORT_E2E=4174 F2027_DIST=dist-b make e2e (défauts : 4173, dist).
e2e: wasm ## Tests navigateurs Playwright (chromium, firefox, webkit)
	cd web && npm run e2e

licences: licences-rust licences-npm licences-python ## Contrôle des licences des dépendances

licences-rust:
	cd engine && cargo deny check licenses

# Licences autorisées : docs/licenses.md (liste de conformite). Exceptions par paquet :
# caniuse-lite (CC-BY-4.0) et lightningcss (MPL-2.0), outils de build non livrés.
licences-npm:
	cd web && npx --yes license-checker-rseidelsohn --excludePrivatePackages \
		--excludePackages "caniuse-lite" --excludePackagesStartingWith "lightningcss" \
		--onlyAllow "MIT;Apache-2.0;BSD-2-Clause;BSD-3-Clause;ISC;Zlib;0BSD;CC0-1.0;BlueOak-1.0.0;Python-2.0" --summary

# xlrd déclare « BSD » sans variante : BSD-3-Clause lu par conformite (docs/licenses.md), d'où l'exclusion.
# Les paquets du projet lui-même (france2027-moteur, MIT) sont contrôlés comme les autres.
licences-python:
	$(UV) run --no-sync uvx pip-licenses --python .venv/bin/python --ignore-packages xlrd --partial-match \
		--allow-only="MIT;Apache-2.0;BSD-2-Clause;BSD-3-Clause;ISC;Zlib;PSF-2.0;Python-2.0;MIT License" --summary

agents-stats: ## Tableau de performance des agents Claude Code
	$(PY) tools/agent_stats.py
