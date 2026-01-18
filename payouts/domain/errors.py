class DomainError(Exception):
    """Base domain error."""


class ValidationError(DomainError):
    pass


class StatusTransitionError(DomainError):
    pass


class NotFoundError(DomainError):
    pass


class IdempotencyConflictError(DomainError):
    pass
