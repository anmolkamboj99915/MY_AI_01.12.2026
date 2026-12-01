# Django blog workspace snapshot

This project tree contains a Django-oriented backend, a React-style frontend source tree, and supporting documentation and scripts. It is one version in the root `projects` archive; it is separate from the `webapp` application.

## Layout

- `backend` contains Django application code, configuration, and tests.
- `frontend\src` contains client pages, components, hooks, and API services.
- `docs` contains design notes.
- `manage.py` and `requirements.txt` are at the project root.

The snapshot does not contain a frontend `package.json`, so npm install, build, and test commands are not defined here. Review the backend settings and project entry points before running migrations or starting services; several archived versions are incomplete.