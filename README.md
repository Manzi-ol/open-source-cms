# Open Source CMS

> Project #97 - [Manzi's 100 GitHub Projects Roadmap](https://github.com/Manzi-ol)

A small Django CMS: Markdown posts with tags, drafts and published states, standalone pages and a clean reader-facing blog.

## Features

- Markdown posts rendered to HTML
- Tags with filtering
- Draft and published states
- Standalone pages
- Auto-generated slugs and a publish toggle
- Admin site for direct editing

## Install and run

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate      # macOS / Linux
pip install -r requirements.txt
python manage.py migrate --run-syncdb
python manage.py seed
python manage.py runserver
```

Open http://127.0.0.1:8000. The SQLite file is created next to `manage.py`.

## Test

```bash
python manage.py test
```

## Layout

| File | Purpose |
|------|---------|
| `app/models.py` | Data model |
| `app/views.py` | Pages and workflows |
| `app/tests.py` | Tests |
| `app/management/commands/seed.py` | Demo data |

## How it works

The `markdown` package renders post bodies to HTML, and the template marks that HTML safe. Drafts are filtered out of every public query, while the editor can still open them. Slugs are generated from the title when left blank and must stay unique.

---

Built by [Manzi](https://github.com/Manzi-ol) - Phase 5: Flagship & Portfolio-Level.

## Deploy

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/Manzi-ol/open-source-cms)

The repo ships a `render.yaml` blueprint, a `Procfile`, and a `Dockerfile`, so it can run on any container host:

```bash
docker build -t open-source-cms .
docker run -p 8000:8000 -e PORT=8000 open-source-cms
```
