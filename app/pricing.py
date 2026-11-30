from datetime import timedelta
from decimal import Decimal, ROUND_HALF_UP


def get_season_multiplier(car, current_date):
    month = current_date.month

    if month in [6, 7, 8]:
        if car.category == "Sport" or car.body_type == "Convertible":
            return Decimal("1.15")

    if month in [12, 1, 2]:
        if car.body_type == "SUV" or car.is_4x4:
            return Decimal("1.15")

    return Decimal("1.00")


def apply_demand(total, demand_multiplier):
    return total * demand_multiplier


def apply_duration_discount(total, days):
    if days >= 7:
        return total * Decimal("0.90")

    return total


def apply_young_driver_surcharge(total, driver_age):
    if driver_age < 25:
        return total * Decimal("1.15")

    return total

def get_weekend_multiplier(current_date, weekend_surcharge):
    if current_date.weekday() in [5, 6]:
        return Decimal("1.00") + Decimal(str(weekend_surcharge))

    return Decimal("1.00")

def calculate_price(
    base_price,
    start_date,
    end_date,
    driver_age,
    car,
    demand_multiplier=Decimal("1.00"),
    weekend_surcharge=0.0
):
    days = (end_date - start_date).days

    if days <= 0:
        raise ValueError("Incorrect number of days")

    total = Decimal("0")
    daily_price = Decimal(str(base_price))

    for day in range(days):
        current_date = start_date + timedelta(days=day)

        multiplier = get_season_multiplier(
            car, current_date
        )

        weekend_multiplier = get_weekend_multiplier(
            current_date, weekend_surcharge
        )

        total += daily_price * multiplier * weekend_multiplier

    total = apply_demand(total, demand_multiplier)

    total = apply_duration_discount(total, days)

    total = apply_young_driver_surcharge(total, driver_age)

    return float(total.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    ))