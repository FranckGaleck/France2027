.PHONY: help install check test lint valider data data-check perf robots agents-stats wasm

UV ?= uv
# Machine à mémoire limitée (WSL2 ~6 Go) : limiter la compilation Rust en parallèle.
export CARGO_BUILD_JOBS ?= 4
PY := $(UV) run python

help: ## Liste des commandes
	@grep -E '^[a-z-]+:.*##' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-14s %s\n", $$1, $$2}'

install: ## Installe les dépendances Python
	$(UV) sync

check: ## Vérifications rapides : registres, traçabilité, tests des outils
	$(PY) tools/check_params.py
	$(PY) tools/check_sources.py
	$(PY) tools/check_tracabilite.py
	$(UV) run pytest tests/tools

test: check ## Tous les tests disponibles
	@if [ -f engine/Cargo.toml ]; then cd engine && cargo test --workspace; fi
	@if [ -d tests ]; then $(UV) run pytest; fi
	@if [ -f web/package.json ]; then cd web && npm test --silent; fi

lint: ## Linters disponibles
	$(UV) run ruff check tools tests
	@if [ -f engine/Cargo.toml ]; then cd engine && cargo clippy --workspace -- -D warnings; fi
	@if [ -f web/package.json ]; then cd web && npm run lint --silent; fi

valider: ## Suite de validation économique
	@if [ -f validation/runner.py ]; then $(PY) -m validation.runner; else echo "Pas encore de moteur : make valider sera actif au J0."; fi

data: ## Pipeline de données
	@if [ -d pipeline ]; then $(PY) -m pipeline all; else echo "Pipeline à créer au J0."; fi

data-check: ## Contrôles des données produites
	@if [ -d pipeline ]; then $(PY) -m pipeline check; else echo "Pipeline à créer au J0."; fi

perf: ## Mesures du budget de performance
	@if [ -f perf/mesurer.py ]; then $(PY) perf/mesurer.py; else echo "Harnais de performance à créer au J0."; fi

robots: ## Campagne de robots joueurs
	@if [ -f playtest/campagne.py ]; then $(PY) -m playtest.campagne; else echo "Robots à créer au J1."; fi

wasm: ## Compile le moteur en WebAssembly
	@if [ -f engine/Cargo.toml ]; then cd engine && wasm-pack build crates/wasm --target web; else echo "Moteur à créer au J0."; fi

agents-stats: ## Tableau de performance des agents Claude Code
	$(PY) tools/agent_stats.py
