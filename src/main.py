"""Расчёт закупки одного товара. Только стандартная библиотека Python."""
import argparse
from dataclasses import dataclass
from typing import Optional, Sequence


@dataclass(frozen=True)
class PurchasePlan:
    name: str
    stock: int
    minimum: int
    target: int
    quantity: int


def calculate_purchase(name: str, stock: int, minimum: int, target: int) -> PurchasePlan:
    """Заказать до целевого запаса, только если остаток ниже минимального."""
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Название товара не должно быть пустым.")
    for label, value in (("Остаток", stock), ("Минимальный запас", minimum),
                         ("Целевой запас", target)):
        if type(value) is not int or value < 0:
            raise ValueError(f"{label}: требуется целое неотрицательное число.")
    if target < minimum:
        raise ValueError("Целевой запас не может быть меньше минимального.")
    quantity = target - stock if stock < minimum else 0
    return PurchasePlan(name.strip(), stock, minimum, target, quantity)


def nonnegative_integer(text: str) -> int:
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError("требуется целое неотрицательное число") from None
    if value < 0:
        raise argparse.ArgumentTypeError("требуется целое неотрицательное число")
    return value


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Расчёт потребности в закупке товара")
    parser.add_argument("--name", required=True, help="название товара")
    parser.add_argument("--stock", required=True, type=nonnegative_integer, help="текущий остаток")
    parser.add_argument("--minimum", required=True, type=nonnegative_integer, help="минимальный запас")
    parser.add_argument("--target", required=True, type=nonnegative_integer, help="целевой запас")
    args = parser.parse_args(argv)
    try:
        plan = calculate_purchase(args.name, args.stock, args.minimum, args.target)
    except ValueError as error:
        parser.error(str(error))
    print(f"Товар: {plan.name}")
    print(f"Остаток: {plan.stock} шт.")
    print(f"Минимальный запас: {plan.minimum} шт.")
    print(f"Целевой запас: {plan.target} шт.")
    print(f"К закупке: {plan.quantity} шт.")
    if plan.quantity == 0:
        print("Закупка не требуется.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
