from django import template
from django.utils.html import format_html

register = template.Library()

AVATAR_COLORS = [
    '#F57C00',
    '#1976D2',
    '#388E3C',
    '#7B1FA2',
    '#C2185B',
    '#00796B',
    '#5D4037',
    '#455A64',
]


@register.simple_tag
def avatar(user, size=40):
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
