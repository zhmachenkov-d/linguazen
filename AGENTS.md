<!-- bmad:context -->
<!-- Verified 2026-12-01 against nested _bmad-output clone (no submodule). Managed by bmad-project-context; edits inside this block are replaced on refresh. Keep anything you want preserved outside the markers. -->

## linguazen

Vocabulary-learning app (flashcards, spaced repetition, quizzes, progress). App stack not chosen yet; tooling assumes Python 3.14 + Node via `.devcontainer/`. Planning and tickets live in `_bmad-output/` (nested clone of `zhmachenkov-d/linguazen.specs`, ignored by this repo). BMad team overrides only under `_bmad/custom/`.

## Policy

- Never push commits to `main`/`master` in `linguazen` or `linguazen.specs`; use a feature branch and open a PR. Never bypass branch protection.
- Never modify `_bmad/` except `_bmad/custom/`.
- Never commit `.env` or secrets; copy from `.env.example` locally.
- `_bmad-output/` is its own git repo and is ignored here — run its git as `git -C _bmad-output`. Keep it current with `scripts/repos.sh sync`. Agents may commit there, but must notify the user and open a PR — never push straight to that repo's default branch.
- Reply to the user in Russian; keep code, identifiers, paths, commands, commit subjects, and PR titles in English. UI locale is undecided — ask before writing user-facing copy.

## Where things are

- Planning, initiatives, tickets: `_bmad-output/` (remote `git@github.com:zhmachenkov-d/linguazen.specs.git`).
- Child-repo helper: `scripts/repos.sh` (`setup` / `sync` / `status`).
- BMad customizations: `_bmad/custom/` only.
- Local git/PR wording detail: `.cursor/rules/git-workflow.mdc` (Conventional Commits).

## Running and verifying

- Before planning or ticket work: if `_bmad-output/` is missing, run `scripts/repos.sh setup`; then `scripts/repos.sh sync` (or `git -C _bmad-output switch main && git -C _bmad-output pull --ff-only`). If sync reports uncommitted changes or a failed fast-forward, stop and ask — never reset, stash, or merge to force it. Do not invent a parallel planning tree.
- App stack and test commands are TBD — do not invent `package.json` / pytest entry points; ask when adding the first application code.
- Dev container provides Python 3.14, Node, and `uv` (see `.devcontainer/devcontainer.json`).

## Conventions that differ from defaults

- Prefer clarifying questions and the smallest change that satisfies the ask; no speculative features or abstractions.
- Do not "improve" unrelated code, comments, or formatting while editing.
- Conventional Commits for commit subjects and PR titles (`feat`, `fix`, `docs`, …); see `.cursor/rules/git-workflow.mdc`.

<!-- /bmad:context -->

## Agent run and verify

Authoritative agent run/verify notes for the baseline. Prefer this section over any TBD stack/test lines inside the managed `bmad:context` block above.

### Local run

From `api/`:

```bash
uv sync
uv run fastapi dev --port 8000
```

From `web/`:

```bash
npm ci
npm run start
```

`npm run start` runs `ng serve` with the project's `proxyConfig` (`web/angular.json` → `proxy.conf.json`) so the browser uses same-origin `/api`.

### Compose bring-up and tear-down

From the repo root:

```bash
docker compose up --build -d
```

Wait/retry until ready (fail on timeout). After verify:

```bash
docker compose down
```

Do not treat a bare non-detached `docker compose up --build` as the complete Compose lifecycle.

### CI verify

Point at `.github/workflows/ci.yml`. Jobs: `api`, `web`, and `semgrep`. Green CI is the package floor — not integrated hello/health proof.

From `api/` (job `api`):

- `uv sync --frozen`
- `uv run pytest`
- `uv run ruff check .`
- `uv run pyright`
- SCA: `uv export --frozen --no-dev --no-emit-project -o requirements-ci.txt`, then `pip-audit -r requirements-ci.txt` (pip-audit may be CI-provisioned)

From `web/` (job `web`):

- `npm ci`
- `npx ng lint`
- `npm run lint:styles`
- `npm test`
- `npm run build -- --configuration=production`
- SCA: `npm audit --audit-level=high`

From repo root (job `semgrep`):

- `semgrep scan --error --config p/python --config p/typescript`

### Hello / health confirmation

**Local:** API `GET http://localhost:8000/health` → JSON `{"status":"ok"}`. Web hello path: Angular dev server on port `4200` calling `/api/health` through the proxy.

**Compose (host):** `GET http://localhost:8000/health` and `GET http://localhost:8080/api/health` both → JSON `{"status":"ok"}`.

From a nested workspace/devcontainer, in-container `localhost` is not the Docker host — prove publish with Docker-host/`127.0.0.1` reachability (for example `docker run --rm --network host curlimages/curl:8.12.1 -fsS http://127.0.0.1:8000/health` and the same for `http://127.0.0.1:8080/api/health`), as established by story 3.1.

### Postgres (`db`) and migrations

- Compose adds unpublished `postgres:17-alpine` as service `db` (no host publish on `5432`). Only `api` uses `DATABASE_URL`; edge ports stay `api` `:8000`, `web` `:8080`.
- Root `.env.example` documents `DATABASE_URL` (`postgresql+asyncpg://…@db:5432/…`), `SESSION_SECRET`, and agreeing `POSTGRES_*`. Compose passes them via `env_file` / `environment` on `db` and `api`. If you already have `.env`, merge new keys manually — `ensure-env` does not merge.
- `api` applies Alembic upgrades to head in FastAPI **lifespan** before serving product routes; failure aborts startup. Default unit tests construct `TestClient(app)` without a context manager (lifespan/migrate does not run) and need no live Postgres.
- **Local prove on the Compose network:** run `api` with `docker compose run --rm api …` or `docker compose exec -T api …` so traffic uses host `db` inside the stack (not a separate host-published Postgres). Example: `docker compose exec -T api uv run alembic current` after detached bring-up.

