[![CI](https://github.com/hdytalhayat/odoo18-erp-ai-harness/actions/workflows/ci.yml/badge.svg)](https://github.com/hdytalhayat/odoo18-erp-ai-harness/actions/workflows/ci.yml)

# Odoo ERP — Odoo 18 Community Edition

A containerized Odoo 18 Community ERP environment with PostgreSQL, designed for custom module development in Docker and assisted by an AI coding harness.

## Tech Stack

| Component  | Technology               |
| ---------- | ------------------------ |
| ERP        | Odoo 18.0 Community      |
| Database   | PostgreSQL 16            |
| Runtime    | Docker + Docker Compose  |
| AI harness | OpenCode (`AGENTS.md`)   |

## Project Structure

```
.
├── addons/              # Custom Odoo modules (mounted to /mnt/extra-addons)
├── oca_addons/          # OCA modules, git-ignored (mounted to /mnt/oca-addons)
├── scripts/             # Helper scripts (fetch_oca.sh)
├── config/              # Odoo configuration (mounted to /etc/odoo)
├── docker-compose.yml   # db + odoo services
├── .env                 # Local credentials (git-ignored)
├── .env.example         # Placeholder template for .env
└── AGENTS.md            # Rules for AI-assisted development
```

## Prerequisites

- Docker Desktop (or Docker Engine + Compose plugin)
- Git

## Setup

1. **Clone the repository**

   ```bash
   git clone https://github.com/Hdytalhayat/odoo18-erp-ai-harness.git
   cd odoo-erp
   ```

2. **Configure credentials**

   ```bash
   cp .env.example .env
   ```

   Edit `.env` and set your database values:

   ```env
   POSTGRES_DB=postgres
   POSTGRES_USER=<your-db-user>
   POSTGRES_PASSWORD=<your-db-password>
   ```

   > The `.env` file is git-ignored. Never commit real credentials.

3. **Start the environment**

   ```bash
   docker compose up -d
   ```

   The `odoo` service waits until the `db` healthcheck passes, so the first boot starts cleanly even on a cold machine.

4. **Open Odoo**

   Visit [http://localhost:8069](http://localhost:8069) and create your database through the setup wizard.

## Custom Module Development

All custom modules live in `./addons/` and are automatically mounted into the container at `/mnt/extra-addons`.

Each module follows the standard Odoo layout:

```
addons/your_module/
├── __manifest__.py
├── models/
├── views/
├── security/
│   └── ir.model.access.csv
└── tests/
```

After adding or changing a module:

```bash
# Update the module list / install or upgrade it (from the Odoo UI, or):
docker compose exec odoo odoo -d <database> -u your_module --stop-after-init
```

Core Odoo files inside the container are never modified — all customization is done through inheritance (`_inherit`) in custom modules. See [`AGENTS.md`](./AGENTS.md) for the full ruleset.

## OCA Modules

OCA addons live in `./oca_addons/` (git-ignored), so third-party code never gets
committed to this repository. Fetch them on the `18.0` branch with:

```bash
./scripts/fetch_oca.sh
```

The script clones `web`, `account-financial-reporting`, `reporting-engine`, and
`server-ux` into `./oca_addons/`, and skips repos that are already cloned. Each
repo root is registered explicitly in `addons_path` in `config/odoo.conf`
(Odoo does not scan subfolders recursively). After changing that config,
recreate the container — a plain `docker compose restart odoo` does not apply
new mounts:

```bash
docker compose up -d --force-recreate odoo
```

Then install modules, e.g.:

```bash
docker compose exec odoo odoo -d erp_dev -i web_responsive,account_financial_report --stop-after-init --http-port=8079
```

`account_financial_report` needs `date_range` (OCA/server-ux) and `report_xlsx`
(OCA/reporting-engine); `report_xlsx` uses Python `xlsxwriter`, already available
in the `odoo:18.0` image.

## CI Pipeline

[`.github/workflows/ci.yml`](.github/workflows/ci.yml) runs on pushes to `main`
and on pull requests. It checks the shell script syntax, compiles Python, parses
every XML file under `./addons/`, and validates `docker compose config`. It then
fetches the OCA addons, starts PostgreSQL, installs `sale_discount_approval`
into a clean `ci_test` database with `--without-demo=all`, and runs its unit
tests. Volumes are always removed at the end, even if a step fails.

## AI-Assisted Development

This project is set up for AI coding agents via the OpenCode harness:

- **`AGENTS.md`** defines the project's development rules: module layout, naming conventions (English technical names, OCA guidelines), mandatory unit tests (`TransactionCase`), and the no-core-edits policy.
- **`opencode.json`** configures the agent tools available in this workspace.

Any AI agent working in this repository reads `AGENTS.md` first, so generated code stays consistent with the project's architecture.

## Useful Commands

```bash
docker compose up -d        # start everything in the background
docker compose ps           # show service status & health
docker compose logs -f odoo # follow Odoo logs
docker compose down         # stop services (data volumes are kept)
docker compose down -v      # stop services AND wipe database/filestore
```

## License

Odoo Community edition is licensed under the GNU LGPLv3. Custom modules in this repository follow the project's internal licensing unless stated otherwise.
