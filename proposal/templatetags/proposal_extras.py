from django import template

register = template.Library()


@register.filter
def get_item(dictionary, key):
    """Template filter to look up a dict value by a variable key, e.g. {{ mydict|get_item:key }}."""
    if not dictionary:
        return None
    return dictionary.get(key)


@register.filter
def replace_underscore(value):
    """Replaces underscores with spaces."""
    if not value:
        return ""
    return str(value).replace('_', ' ')

