"""BUG 4: decide whether a model-written query may run."""


def allowed(sql):
    return sql.strip().lower().startswith("select")
