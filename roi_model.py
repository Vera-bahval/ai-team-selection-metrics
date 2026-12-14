"""Расчётный сценарий экономики отбора. Объёмы и ставки являются допущениями."""

from dataclasses import dataclass, replace
import math


@dataclass(frozen=True)
class Operation:
    name: str
    role: str
    volume_at_60: int
    before_minutes: int
    typical_minutes: int
    exception_minutes: int


OPERATIONS = (
    Operation("03 · Регистрация и дубли", "Координатор", 60, 10, 3, 10),
    Operation("04 · Подготовка и подтверждение скрининга", "Координатор", 50, 30, 10, 30),
    Operation("07–08 · Проверка комплекта и передача эксперту", "Координатор", 30, 18, 6, 18),
    Operation("09 · Ревью тестового и фиксация доказательств", "Эксперт", 30, 55, 25, 55),
    Operation("16 · Закрытие и отправка уведомления", "Координатор", 40, 7, 2, 7),
)


@dataclass(frozen=True)
class Parameters:
    monthly_cards: int = 60
    exception_rate: float = 0.20
    coordinator_rate: int = 1000
    expert_rate: int = 1800
    cancellable_hours: float = 0
    contractor_rate: int = 1800
    startup_cost: int = 36000
    monthly_fixed: int = 4000
    per_card_cost: int = 50


BASE = Parameters()
CONTRACT_CASE = replace(BASE, cancellable_hours=10)


def estimate(params):
    labor = []
    for operation in OPERATIONS:
        volume = params.monthly_cards * operation.volume_at_60 / 60
        after_minutes = (1 - params.exception_rate) * operation.typical_minutes + params.exception_rate * operation.exception_minutes
        before_hours = volume * operation.before_minutes / 60
        after_hours = volume * after_minutes / 60
        labor.append({
            "operation": operation, "volume": volume, "after_minutes": after_minutes,
            "before_hours": before_hours, "after_hours": after_hours, "hours_saved": before_hours - after_hours,
        })
    before_hours = sum(item["before_hours"] for item in labor)
    after_hours = sum(item["after_hours"] for item in labor)
    coordinator_hours = sum(item["hours_saved"] for item in labor if item["operation"].role == "Координатор")
    expert_hours = sum(item["hours_saved"] for item in labor if item["operation"].role == "Эксперт")
    released_hours = coordinator_hours + expert_hours
    contract_cut = min(params.cancellable_hours, max(0, expert_hours))
    capacity_value = coordinator_hours * params.coordinator_rate + expert_hours * params.expert_rate
    remaining_capacity_value = capacity_value - contract_cut * params.expert_rate
    gross = contract_cut * params.contractor_rate
    operating = params.monthly_fixed + params.monthly_cards * params.per_card_cost
    net = gross - operating
    net_year = 12 * net - params.startup_cost
    year_cost = params.startup_cost + 12 * operating
    cash_before = params.cancellable_hours * params.contractor_rate
    cash_after = cash_before - gross + operating
    return {
        "labor": labor, "before_hours": before_hours, "after_hours": after_hours,
        "released_hours": released_hours, "coordinator_hours": coordinator_hours, "expert_hours": expert_hours,
        "contract_cut": contract_cut, "capacity_value": capacity_value, "remaining_capacity_value": remaining_capacity_value,
        "gross": gross, "operating": operating, "net": net, "net_year": net_year,
        "roi": 100 * net_year / year_cost if year_cost else None, "payback": params.startup_cost / net if net > 0 else None,
        "cash_before_card": cash_before / params.monthly_cards if params.monthly_cards else None,
        "cash_after_card": cash_after / params.monthly_cards if params.monthly_cards else None,
    }


SCENARIOS = (
    ("Без подтверждённого сокращения", BASE),
    ("Если убрать 10 оплачиваемых ч", CONTRACT_CASE),
    ("Низкий объём с подрядом", replace(CONTRACT_CASE, monthly_cards=30, exception_rate=0.35)),
    ("Рост с подрядом", replace(CONTRACT_CASE, monthly_cards=90, exception_rate=0.15)),
)


LATE_OPERATIONS = {
    "interview_prep": ("10–11 · Вопросы и протокол", "Техэксперт"),
    "decision": ("13 · Решение и фиксация основания", "Руководитель"),
    "offer_approval": ("14 · Согласование условий", "Руководитель"),
    "offer_followup": ("14–15 · Подготовка письма и фиксация ответа", "Координатор"),
}


def summarize_late_stage(snapshot):
    """Calculate measured replay time and, when provided, a monthly scenario."""
    def minutes(value):
        if type(value) not in (float, int) or not math.isfinite(value) or value < 0:
            raise ValueError("Введите неотрицательные численные значения минут.")
        return value

    def quantity(value, minimum=0):
        if type(value) is not int or value < minimum:
            raise ValueError("Проверьте целое число операций или участников.")
        return value

    if type(snapshot) is not dict or snapshot.get("schema") != 1 or snapshot.get("scenario") != "controlled_replay":
        raise ValueError("Ожидается JSON тестового хронометража.")
    duration_source = snapshot.get("interview_duration_source")
    if duration_source not in ("observed", "n8n_planned_slot"):
        raise ValueError("Укажите источник длительности интервью.")
    live = minutes(snapshot["interview_minutes"]) * quantity(snapshot["experts_per_interview"], minimum=1)
    rows = snapshot.get("rows")
    if not isinstance(rows, list) or len(rows) != len(LATE_OPERATIONS):
        raise ValueError("В результате нужны четыре операции.")
    result_rows = {}
    for row in rows:
        if not isinstance(row, dict) or row.get("stage") not in LATE_OPERATIONS or row["stage"] in result_rows:
            raise ValueError("Проверьте коды операций и дубликаты.")
        count = row["monthly_count"]
        result_rows[row["stage"]] = (
            minutes(row["asis_minutes"]), minutes(row["tobe_minutes"]), None if count is None else quantity(count)
        )
    complete_month = all(count is not None for _, _, count in result_rows.values())
    monthly_intakes = snapshot.get("monthly_intakes")
    if monthly_intakes is not None:
        quantity(monthly_intakes, minimum=1)
    return {
        "rows": result_rows,
        "live": live,
        "duration_source": duration_source,
        "per_route_before": live + sum(item[0] for item in result_rows.values()),
        "per_route_after": live + sum(item[1] for item in result_rows.values()),
        "monthly_intakes": monthly_intakes,
        "monthly_before": (live * result_rows["interview_prep"][2] +
                           sum(before * count for before, _, count in result_rows.values())) / 60 if complete_month else None,
        "monthly_after": (live * result_rows["interview_prep"][2] +
                          sum(after * count for _, after, count in result_rows.values())) / 60 if complete_month else None,
    }
