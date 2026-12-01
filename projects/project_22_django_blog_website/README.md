# Django blog experiment (project 22)

This snapshot contains Django blog models, views, templates, and layered settings. It is one experiment in the larger `projects` archive, not the canonical application for the workspace.

The nested project at `django_blog_website` includes its own `manage.py` and requirements file. Its URL configuration imports `frontend.urls` and `api.urls`, which are not present in this snapshot; the outer `manage.py` also targets a settings package that is not present at the outer directory level. Treat the project as unfinished rather than assuming the server starts successfully.

Review the selected entry point and settings before installing dependencies or applying migrations. Do not copy secret keys from any archived settings file into a deployment.
