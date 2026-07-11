from django import template

register = template.Library()


@register.simple_tag(takes_context=True)
def nav_active(context, *url_names):
    request = context.get('request')
    if not request or not getattr(request, 'resolver_match', None):
        return ''
    match = request.resolver_match
    if not match.namespace or not match.url_name:
        return ''
    current = f'{match.namespace}:{match.url_name}'
    return 'active' if current in url_names else ''
