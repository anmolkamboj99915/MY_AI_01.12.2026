# AI workspace

This repository is a collection of related experiments and project snapshots, not one installable application. The directories have independent dependencies and maturity levels; use the manifest and entry point inside the project you intend to run.

## Project map

| Path | What it contains |
| --- | --- |
| `Anmol4\core_modifier` | Python import-analysis and rewrite utility. It defaults to a dry run and expects a local project-path list at runtime. |
| `Anmol4\self_healing_engine` | Staged Python repair tool with analysis, patching, testing, validation, history, and rollback components. |
| `Anmol4\autotracker` | Tkinter desktop application for tracking file activity. |
| `webapp` | The largest Django application: generator, health, and user API apps backed by a versioned `core` code-generation system. |
| `webapp - Copy` | A separate snapshot of the Django workspace; treat it as an archive, not as the canonical install location. |
| `projects\project_16_DjangoBlogWebsite` | Blog experiment split into backend and frontend source trees. The frontend source currently has no npm manifest. |
| `projects\project_22_django_blog_website` | Later Django blog experiment. Its nested URL configuration references frontend and API modules absent from this snapshot, so it is unfinished. |
| `projects\project_*` | Earlier blog and simple-site iterations retained for comparison; they are not a single versioned package. |
| `projects\attractive-site`, `projects\simple-site` | Small web starter folders; see their READMEs for current scaffold limitations. |
| `broken2_fixed copy.py` | Standalone Python example retained at the workspace root. |

## Running the main Django workspace

The `webapp` application has its own `requirements.txt` and Django `manage.py`. In PowerShell:

```powershell
cd webapp
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:DJANGO_SECRET_KEY = "replace-with-a-local-development-key"
python manage.py check
python manage.py runserver
```

The root endpoint is `GET /`. Generator routes are declared in `apps\generator\urls.py`; generation is dispatched to a daemon thread and its job state is queried separately. This is an experimental local workflow, not a durable production task queue.

## Working with snapshots

- Install dependencies from the selected project's own manifest; do not combine all `requirements.txt` files into one environment.
- Read a project's `manage.py`, settings, and route configuration before running it. Several snapshots are incomplete and may not start as-is.
- Keep credentials, `.env` files, local databases, generated output, logs, and machine-specific path lists outside the public source tree.
- Versioned and copied folders are preserved as historical experiments. Changes to one copy do not automatically apply to the others.
