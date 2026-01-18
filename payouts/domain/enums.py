from enum import StrEnum


class Currency(StrEnum):
    EUR = "EUR"
    USD = "USD"
    RUB = "RUB"


class PayoutStatus(StrEnum):
    NEW = "NEW"
    PROCESSING = "PROCESSING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    CANCELED = "CANCELED"
