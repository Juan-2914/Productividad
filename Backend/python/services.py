from __future__ import annotations

from datetime import date
from typing import Any


class InvalidState(ValueError):
    """Raised when a client submits invalid application data."""


def validate_state(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise InvalidState("El estado debe ser un objeto JSON.")

    for key in ("g", "i"):
        if not isinstance(value.get(key), dict):
            raise InvalidState(f"Falta el objeto de categorías '{key}'.")
        for category, amount in value[key].items():
            if not isinstance(category, str) or not category.strip():
                raise InvalidState("Las categorías no pueden estar vacías.")
            if isinstance(amount, bool) or not isinstance(amount, (int, float)):
                raise InvalidState(f"El presupuesto de '{category}' debe ser numérico.")
            if amount < 0:
                raise InvalidState(f"El presupuesto de '{category}' no puede ser negativo.")

    for key in ("tx", "h", "v", "m", "med", "cr", "ej", "ev"):
        if key in value and not isinstance(value[key], list):
            raise InvalidState(f"'{key}' debe ser una lista.")

    transactions = value.get("tx", [])
    for index, transaction in enumerate(transactions):
        if not isinstance(transaction, dict):
            raise InvalidState(f"La transacción {index + 1} no es válida.")
        if transaction.get("t") not in ("G", "I"):
            raise InvalidState(f"El tipo de la transacción {index + 1} no es válido.")
        try:
            date.fromisoformat(transaction["f"])
            amount = transaction["m"]
        except (KeyError, TypeError, ValueError) as error:
            raise InvalidState(f"La transacción {index + 1} necesita una fecha válida.") from error
        if isinstance(amount, bool) or not isinstance(amount, (int, float)) or amount <= 0:
            raise InvalidState(f"El importe de la transacción {index + 1} debe ser positivo.")
        if not isinstance(transaction.get("c"), str) or not transaction["c"].strip():
            raise InvalidState(f"La transacción {index + 1} necesita una categoría.")

    return value


def finance_summary(state: dict[str, Any], month: str) -> dict[str, Any]:
    try:
        year, month_number = (int(part) for part in month.split("-", maxsplit=1))
        if not 1 <= month_number <= 12:
            raise ValueError
    except (AttributeError, TypeError, ValueError) as error:
        raise InvalidState("El periodo debe tener el formato AAAA-MM.") from error

    expenses: dict[str, float] = {}
    income: dict[str, float] = {}
    total_expenses = 0.0
    total_income = 0.0
    for transaction in state.get("tx", []):
        if not transaction.get("f", "").startswith(f"{year:04d}-{month_number:02d}-"):
            continue
        amount = float(transaction["m"])
        if transaction["t"] == "G":
            expenses[transaction["c"]] = expenses.get(transaction["c"], 0) + amount
            total_expenses += amount
        else:
            income[transaction["c"]] = income.get(transaction["c"], 0) + amount
            total_income += amount

    return {
        "period": f"{year:04d}-{month_number:02d}",
        "expenses": expenses,
        "income": income,
        "total_expenses": total_expenses,
        "total_income": total_income,
        "net": total_income - total_expenses,
    }
