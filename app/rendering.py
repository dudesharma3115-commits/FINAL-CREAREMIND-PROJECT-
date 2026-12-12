from jinja2 import StrictUndefined, select_autoescape
from jinja2.sandbox import SandboxedEnvironment
from jinja2.exceptions import TemplateError, SecurityError

# Sandboxed Jinja environment: no arbitrary Python object access or unsafe calls.
env = SandboxedEnvironment(
    autoescape=select_autoescape(enabled_extensions=("html", "htm", "xml"), default_for_string=True),
    undefined=StrictUndefined,
)
env.globals.clear()
env.filters.clear()
# Keep a small, predictable set of harmless filters.
env.filters.update({
    "e": lambda value: str(value),
    "upper": lambda value: str(value).upper(),
    "lower": lambda value: str(value).lower(),
    "title": lambda value: str(value).title(),
    "trim": lambda value: str(value).strip(),
})

def render_template(source: str, variables: dict) -> str:
    try:
        template = env.from_string(source)
        return template.render(**variables)
    except (TemplateError, SecurityError, TypeError, ValueError) as exc:
        raise ValueError(f"Template rendering failed: {exc.__class__.__name__}") from exc
