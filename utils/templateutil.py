import jinja2

environment = jinja2.Environment(
    loader=jinja2.FileSystemLoader('/'),
    undefined=jinja2.StrictUndefined,
)


def render(content, **kwargs):
    template = jinja2.Template(content)

    if content.startswith('file://'):
        path = content[7:]
        template = environment.get_template(path)

    return template.render(**kwargs)

