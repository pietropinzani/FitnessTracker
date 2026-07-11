from django import template
from django.utils.html import format_html

register = template.Library()

# A small palette of Material-ish colors, picked deterministically from the
# username so the same person always gets the same color.
AVATAR_COLORS = [
    '#F57C00',  # orange (brand primary)
    '#1976D2',  # blue
    '#388E3C',  # green
    '#7B1FA2',  # purple
    '#C2185B',  # pink
    '#00796B',  # teal
    '#5D4037',  # brown
    '#455A64',  # blue grey
]


@register.simple_tag
def avatar(user, size=40):
    """Renders a circular avatar for the user: their uploaded profile
    picture if they have one, otherwise a colored circle with their
    initial (deterministic color, based on the username). Usage:
    {% avatar user 32 %}"""
    username = getattr(user, 'username', '') or ''
    if not username:
        return ''

    picture = getattr(user, 'profile_picture', None)
    if picture:
        try:
            url = picture.url
        except ValueError:
            url = None
        if url:
            return format_html(
                '<img src="{0}" alt="{1}" class="avatar-circle" '
                'style="width:{2}px;height:{2}px;object-fit:cover;">',
                url, username, size,
            )

    initial = username[0].upper()
    color = AVATAR_COLORS[sum(ord(c) for c in username) % len(AVATAR_COLORS)]
    font_size = max(12, int(size * 0.45))
    return format_html(
        '<span class="avatar-circle" style="width:{0}px;height:{0}px;'
        'line-height:{0}px;background-color:{1};font-size:{2}px;">{3}</span>',
        size, color, font_size, initial,
    )
