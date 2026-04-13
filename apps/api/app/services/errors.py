class ResourceNotFoundError(Exception):
    """Raised when a requested resource is not present."""


class ResourceConflictError(Exception):
    """Raised when a resource create request would conflict with existing state."""


class ProviderConfigurationError(Exception):
    """Raised when an external provider is selected but cannot be used safely."""
