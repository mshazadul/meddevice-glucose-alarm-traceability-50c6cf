"""Tags that tie a test to the requirement it verifies."""


def verifies(*req_ids):
    """Mark a test as verifying one or more requirements."""
    def mark(fn):
        fn.requirements = tuple(req_ids)
        return fn
    return mark


def support(reason):
    """Mark a helper test that checks the tooling, not a requirement."""
    def mark(fn):
        fn.support = reason
        return fn
    return mark
