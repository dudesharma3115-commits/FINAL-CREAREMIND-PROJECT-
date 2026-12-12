# Implementation Notes

## Architecture
The application uses a simple layered structure:
1. `app/main.py` defines HTTP routes, request handling and response contracts.
2. `app/schemas.py` validates incoming payloads and documents response models.
3. `app/database.py` owns SQLite connection setup and schema initialization.
4. `app/rendering.py` isolates sandboxed template rendering.
5. `static/index.html` provides the dashboard and local preview experience.

## Main business rules
- A template must have a non-empty name, subject and HTML body.
- Name length is limited to 100 characters; subject to 200; HTML body to 100,000.
- Updates must contain at least one non-null field.
- A missing template returns HTTP 404.
- Preview rendering is available only for an existing template.
- Unknown template variables fail with a controlled HTTP 422 response.
- Preview output is never sent to an email provider.

## Persistence
SQLite stores template ID, name, subject, HTML source, creation timestamp and last-update timestamp. SQL parameters are bound rather than interpolated from user input.

## Rendering safety
Jinja2's `SandboxedEnvironment` limits template access. Auto-escaping is enabled for string templates so variable values are escaped before insertion into HTML. A strict undefined policy makes missing variables explicit. The dashboard renders returned HTML in an iframe with `sandbox=""`.

## Verification
The automated test suite covers:
- Health endpoint.
- Create, list, retrieve, update and delete.
- Preview output and HTML escaping.
- Invalid input and missing variables.
- Empty update payload.

## Run and verify
```bash
pip install -r requirements.txt
pytest -q
uvicorn app.main:app --reload
```
Visit `/docs` to inspect and exercise the generated OpenAPI contract.
