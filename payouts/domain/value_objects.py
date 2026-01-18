from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

from .errors import ValidationError


@dataclass(frozen=True)
class Money:
    amount: Decimal
    currency: str

    @staticmethod
    def create(amount: str | int | float | Decimal, currency: str) -> "Money":
        try:
            dec = Decimal(str(amount))
        except (InvalidOperation, ValueError) as e:
            raise ValidationError("Invalid amount format") from e

        if dec <= 0:
            raise ValidationError("Amount must be positive")

        dec = dec.quantize(Decimal("0.01"))

        if not isinstance(currency, str) or len(currency) != 3:
            raise ValidationError("Currency must be 3-letter code")
        return Money(amount=dec, currency=currency.upper())
