class DomainError(Exception):
    """Base exception for domain and business rule violations."""

    def __init__(self, message: str, error_code: str = "DOMAIN_ERROR") -> None:
        super().__init__(message)
        self.message = message
        self.error_code = error_code


class EntityNotFoundError(DomainError):
    """Raised when a requested resource does not exist."""

    def __init__(self, entity: str, identifier: int | str) -> None:
        super().__init__(
            message=f"{entity} with identifier '{identifier}' was not found.",
            error_code="ENTITY_NOT_FOUND",
        )


class DuplicateEntityError(DomainError):
    """Raised when creating or updating violates a uniqueness constraint."""

    def __init__(self, entity: str, field: str, value: str) -> None:
        super().__init__(
            message=f"{entity} with {field} '{value}' already exists.",
            error_code="DUPLICATE_ENTITY",
        )


class BusinessRuleError(DomainError):
    """Raised when an operation violates a domain business rule."""

    def __init__(self, message: str) -> None:
        super().__init__(message=message, error_code="BUSINESS_RULE_VIOLATION")


class InvalidStatusTransitionError(BusinessRuleError):
    """Raised when attempting an unsupported ticket status transition."""

    def __init__(self, current: str, target: str) -> None:
        super().__init__(message=f"Cannot transition ticket status from '{current}' to '{target}'.")
