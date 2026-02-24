"""Custom exceptions for the Secret Santa project."""


class SecretSantaError(Exception):
    """Base exception for all application-specific errors."""


class CSVFormatError(SecretSantaError):
    """Raised when a CSV file is malformed or missing required columns."""


class DataValidationError(SecretSantaError):
    """Raised when input data violates business rules."""


class ImpossibleAssignmentError(SecretSantaError):
    """Raised when no valid Secret Santa assignment can be produced."""
