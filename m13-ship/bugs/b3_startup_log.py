"""BUG 3: the line logged when the service starts."""


def startup_line(settings):
    return "starting with " + ", ".join(f"{k}={v}" for k, v in settings.items())
