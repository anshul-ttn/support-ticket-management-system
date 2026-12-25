# Create a new Django app

Create and fully wire a new Django app into this project (`backend/`).

This command applies **only** to `backend/`. Do not touch `frontend/` or other packages.

## Input

App name: `$ARGUMENTS`

Treat the text after this command as `app_name` (e.g. `/new-django-app catalog` → `catalog`).

If `$ARGUMENTS` is empty or missing, stop and ask for the app name. Do not invent one.

## Preconditions

- Read and follow `AGENTS.md` in this package (`backend/AGENTS.md`).
- Work only inside `backend/` unless using the venv at `../.venv`.
- Use the workspace venv: `../.venv/bin/python` (never create a `.venv` inside `backend/`).

## Validate `app_name`

Before creating anything:

1. Must be a valid Python identifier: lowercase letters, digits, underscores; must start with a letter or underscore.
2. Prefer snake_case (e.g. `catalog`, `order_items`). Reject kebab-case or spaces.
3. Must not already exist as a directory under this project root.
4. Must not collide with reserved names (`config`, `django`, `test`, `manage`, etc.).

If invalid or already exists, stop and explain — do not partially create files.

## Steps

Run from this package root (`backend/`):

1. **Scaffold the app**
   ```bash
   ../.venv/bin/python manage.py startapp <app_name>
   ```

2. **Register the app** in `config/settings.py` → `INSTALLED_APPS`  
   Append `"<app_name>"` after `rest_framework` (or after other local apps). Keep Django contrib apps and `rest_framework` above local apps.

3. **Add DRF-ready module stubs** in the new app (only if missing):
   - `serializers.py` — empty module with a short docstring (no models yet).
   - `urls.py` — empty `urlpatterns = []` and `app_name = "<app_name>"`.
   - Leave `models.py`, `views.py`, `admin.py`, `apps.py` as `startapp` created them unless a change is required for wiring.

4. **Mount URLs** in `config/urls.py`:
   - Ensure `include` is imported from `django.urls`.
   - Add: `path("api/<app_name>/", include("<app_name>.urls"))`
   - Keep `admin/` intact. Do not remove other includes.

5. **Verify**
   ```bash
   ../.venv/bin/python manage.py check
   ```
   Fix any issues before finishing.

## Do not

- Add models, viewsets, or business logic unless the user asked in the same message.
- Add new third-party packages.
- Create migrations unless models were added.
- Commit or push.
- Modify anything under `frontend/`.

## Output

Report briefly:
- App path created
- Files added/updated (`settings.py`, `urls.py`, stubs)
- Confirmation that `manage.py check` passed
- How to hit the mount path: `/api/<app_name>/`
