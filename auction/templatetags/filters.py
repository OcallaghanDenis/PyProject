from django import template

register = template.Library()

@register.filter(name='has_group')
def has_group(user, group_name):
    return user.groups.filter(name=group_name).exists()

@register.filter(name='euro')
def euro(value):
    """Egész számot szépen formázva euróban jelenít meg."""
    try:
        value = int(value)
        return f"{value:,.0f} €".replace(",", " ")
    except:
        return value
