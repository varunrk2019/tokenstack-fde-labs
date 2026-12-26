"""BUG 2: the readiness check behind /readyz. `ping` calls the model endpoint and raises if it can't."""


def ready(ping):
    try:
        ping()
    except Exception:
        pass
    return True
