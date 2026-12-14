"""Dashboard for the AI-team selection case study."""

from base64 import b64decode
from collections import Counter
from dataclasses import replace
from datetime import date, datetime, timedelta, timezone
from math import ceil
from os import getenv
from pathlib import Path
from statistics import median
from zlib import decompress
import json

import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from roi_model import BASE, LATE_OPERATIONS, SCENARIOS, estimate, summarize_late_stage


TZ = timezone(timedelta(hours=3))
DAY = timedelta(days=1)
DEMO_START = date(2026, 11, 16)
DEMO_END = date(2026, 11, 29)
DEMO = json.loads(decompress(b64decode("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")))
CHANNELS = {
    "telegram": "Telegram", "yandex_form": "Яндекс Формы", "email": "Почта",
    "manual": "Вручную", "unknown": "Канал не указан", "": "Уровень вакансии",
}
SKILLS = {
    "profile": "Профиль вакансии", "screening": "Скрининг", "communication": "Сводка переписки",
    "code_review": "Ревью кода", "code_followup": "Уточнение по коду",
    "interview_questions": "Вопросы к интервью", "interview_protocol": "Протокол интервью",
    "finalist_summary": "Сводка для решения", "offer_reply": "Ответ на оффер",
}
STAGES = {
    "PROFILE": "01 · Профиль", "MATERIALS": "03 · Материалы", "SCREEN": "04 · Скрининг",
    "CONTACT": "05 · Условия", "TEST": "06 · Тестовое", "CHECK": "07 · Комплект",
    "REVIEW": "09 · Ревью", "SLOTS": "10 · Слоты", "INTERVIEW": "11 · Интервью",
    "RECOMMEND": "12 · Рекомендация", "DECISION": "13 · Решение", "RESERVE": "13 · Резерв",
    "OFFER_APPROVAL": "14 · Оффер", "OFFER_WAIT": "15 · Ответ", "CLOSED": "16 · Закрытие",
}
ROLES = {"coordinator": "Координатор", "expert": "Техэксперт", "manager": "Руководитель"}
REASONS = {
    "citation_unverified": "Неподтверждённая цитата", "invalid_output": "Некорректный ответ",
    "model_unavailable": "Модель недоступна", "model_unconfigured": "Модель не настроена",
    "no_sources": "Нет разрешённых материалов", "unknown": "Причина не уточнена",
}
NEXT_STEPS = {
    "citation_unverified": "Сверить цитату с исходным материалом и подтвердить вывод вручную. При нехватке данных запросить уточнение.",
    "invalid_output": "Сверить структуру ответа в n8n и при необходимости подготовить вывод вручную.",
    "model_unavailable": "Проверить HTTP-ответ модели в n8n. Если задача срочная, проверить материалы вручную.",
    "model_unconfigured": "Проверить настройки модели и передать подготовку черновика ответственному.",
    "no_sources": "Проверить доступ к исходным материалам и запросить недостающий источник.",
    "unknown": "Найти результат задачи в защищённом журнале n8n и уточнить причину.",
}
OFFER = {
    "accepted": "Приняты", "declined": "Отклонены", "expired": "Истёк срок",
    "withdrawn": "Отозваны", "active": "В ожидании",
}
TERMINAL = set(OFFER) - {"active"}
INK, MUTED, GRID = "#172b41", "#52677e", "#e3eaf1"
BLUE, TEAL, ORANGE, PURPLE, GRAY = "#265ba3", "#087e79", "#b7512b", "#7156a1", "#718399"
CHANNEL_COLORS = dict(zip(CHANNELS, [BLUE, TEAL, "#bd6a36", PURPLE, GRAY, "#7b929f"]))


def lookup(labels, key):
    return labels.get(key, "Не указано")


def when(value):
    try:
        instant = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return instant.astimezone(TZ) if instant.tzinfo is not None else None
    except (AttributeError, TypeError, ValueError):
        return None


def local_date(value):
    instant = when(value)
    return instant.date() if instant else None


def in_period(value, start, end):
    stamp = local_date(value)
    return bool(stamp and start <= stamp <= end)


def screening_hours(row):
    start, end = when(row["screen_started_at"]), when(row["screen_decided_at"])
    return (end - start).total_seconds() / 3600 if start and end and end >= start else None


def divide(numerator, denominator):
    return 100 * numerator / denominator if denominator else None


def number(value):
    if value is None:
        return "—"
    return f"{value:,.1f}".rstrip("0").rstrip(".").replace(",", " ").replace(".", ",")


def period_label(start, end, short=False):
    fmt = "%d.%m" if short else "%d.%m.%Y"
    return f"{start:{fmt}}–{end:{fmt}}" if start != end else f"{start:{fmt}}"


def summarize(cards, jobs):
    hours = sorted(hour for row in cards if (hour := screening_hours(row)) is not None)
    tests = [row for row in cards if row["test_issued_at"] and (row["test_submitted_at"] or row["closed_at"])]
    closed = [row for row in cards if row["closed_at"]]
    offers = Counter(row["offer_state"] for row in cards
                     if row["offer_state"] == "active"
                     or (row["offer_state"] in TERMINAL and row["offer_outcome_at"]))
    return {
        "count": len(cards), "hours": hours, "screen": median(hours) if hours else None,
        "tests": (sum(bool(row["test_submitted_at"]) for row in tests), len(tests)),
        "offers": (offers["accepted"], sum(offers[state] for state in TERMINAL)), "offer_breakdown": offers,
        "closure": (sum(row["has_close_reason"] and row["notification_state"] == "sent" and bool(row["notified_at"])
                        for row in closed), len(closed)),
        "errors": (sum(row["status"] == "failed" for row in jobs), len(jobs)),
    }


def metrics_in(cards, jobs, start, end):
    return summarize([row for row in cards if in_period(row["created_at"], start, end)],
                     [row for row in jobs if in_period(row["finished_at"], start, end)])


def buckets(cards, jobs, start, end, weekly):
    cursor = start
    result = []
    while cursor <= end:
        stop = min(end, cursor + timedelta(days=(6 - cursor.weekday()) if weekly else 0))
        result.append((period_label(cursor, stop, short=True), metrics_in(cards, jobs, cursor, stop),
                       Counter(row["source"] for row in cards if in_period(row["created_at"], cursor, stop))))
        cursor = stop + DAY
    return result


def style(fig, height=340, legend=False, right=24):
    fig.update_layout(
        height=height, margin=dict(l=12, r=right, b=42, t=16), font=dict(family="Arial", size=13, color=INK),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", separators=", ",
        showlegend=legend, legend=dict(orientation="h", y=1.04, x=0, font_size=12),
        hoverlabel=dict(font_size=13, bgcolor="white", font_color=INK),
    )
    fig.update_xaxes(gridcolor=GRID, linecolor=GRID, zerolinecolor=GRID, automargin=True, fixedrange=True)
    fig.update_yaxes(gridcolor=GRID, linecolor=GRID, zerolinecolor=GRID, automargin=True, fixedrange=True)
    return fig


def bars_with_total(fig, labels, totals):
    fig.add_trace(go.Scatter(x=labels, y=totals, mode="text",
                             text=[str(n) if n else "" for n in totals], textposition="top center",
                             textfont=dict(color=INK, size=13), hoverinfo="skip", showlegend=False,
                             cliponaxis=False))


def intake_chart(points, channels):
    labels = [label for label, _, _ in points]
    fig = go.Figure()
    for channel in channels:
        counts = [items[channel] for _, _, items in points]
        if any(counts):
            fig.add_bar(x=labels, y=counts, name=CHANNELS[channel], marker_color=CHANNEL_COLORS[channel],
                        hovertemplate="%{x}<br>%{y} карточек<extra>%{fullData.name}</extra>")
    totals = [metric["count"] for _, metric, _ in points]
    bars_with_total(fig, labels, totals)
    fig.update_layout(barmode="stack")
    fig.update_yaxes(title="Карточки, шт.", range=[0, max(1, max(totals, default=0) * 1.18)], dtick=1 if max(totals, default=0) < 8 else None)
    fig.update_xaxes(type="category", tickangle=-35 if len(labels) > 9 else 0)
    return style(fig, 344, legend=True)


def funnel_chart(cards):
    count = len(cards)
    names = ["Регистрация", "Старт скрининга", "Выдали тестовое", "Сдали тестовое", "Начали ревью"]
    values = [count] + [sum(bool(row[key]) for row in cards)
                        for key in ("screen_started_at", "test_issued_at", "test_submitted_at", "reached_review")]
    text = [f"{n}  ·  {number(divide(n, count))}%" if count else "0" for n in values]
    fig = go.Figure(go.Bar(y=names, x=values, orientation="h", text=text, textposition="outside",
                           marker_color=["#244f89", "#2d68a6", "#367fb5", "#408d9b", TEAL],
                           cliponaxis=False, hovertemplate="%{y}<br>%{x} карточек<extra></extra>"))
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(title="Карточки, шт.", range=[0, max(1, count * 1.34)])
    return style(fig, 344, right=30)


def screening_chart(points):
    labels = [label for label, _, _ in points]
    values = [metric["screen"] for _, metric, _ in points]
    samples = [len(metric["hours"]) for _, metric, _ in points]
    fig = go.Figure(go.Scatter(x=labels, y=values, mode="lines+markers+text",
                               text=[number(v) if v is not None else "" for v in values], textposition="top center",
                               line=dict(color=BLUE, width=3), marker=dict(color=BLUE, size=9),
                               customdata=samples, hovertemplate="%{x}<br>%{y:.1f} ч · n=%{customdata}<extra></extra>"))
    fig.add_hline(y=36, line_color=ORANGE, line_dash="dash", annotation_text="Ориентир 36 ч",
                  annotation_position="bottom right", annotation_font_color=ORANGE)
    fig.update_yaxes(title="Календарные часы", rangemode="tozero",
                     range=[0, max([36, *(v for v in values if v is not None)]) * 1.28])
    fig.update_xaxes(type="category", tickangle=-35 if len(labels) > 9 else 0)
    return style(fig)


def screening_distribution(current, previous):
    limits = [0, 12, 24, 36, 48, 60, 72, float("inf")]
    names = ["0–<12", "12–<24", "24–<36", "36–<48", "48–<60", "60–<72", "72+"]
    fig = go.Figure()
    series = [("Текущий период", current, BLUE)]
    if previous is not None:
        series.append(("Предыдущий период", previous, "#9cacc3"))
    for name, hours, color in series:
        counts = [sum(lo <= hour < hi for hour in hours) for lo, hi in zip(limits, limits[1:])]
        fig.add_bar(x=names, y=counts, name=f"{name} (n={len(hours)})", marker_color=color,
                    text=[n or "" for n in counts], textposition="outside", cliponaxis=False,
                    hovertemplate="%{x} ч<br>%{y} карточек<extra>%{fullData.name}</extra>")
    fig.update_layout(barmode="group")
    fig.update_xaxes(title="Интервал, ч", type="category")
    fig.update_yaxes(title="Карточки, шт.", rangemode="tozero")
    return style(fig, 340, legend=True)


def outcomes_chart(current, previous):
    indicators = ["Сдано тестовое", "Оффер принят", "Отправка при закрытии"]
    fig = go.Figure()
    periods = [("Текущий период", current, TEAL)]
    if previous is not None:
        periods.append(("Предыдущий период", previous, "#9cacc3"))
    for label, summary, color in periods:
        counts = [summary[key] for key in ("tests", "offers", "closure")]
        rates = [divide(*count) for count in counts]
        fig.add_bar(x=indicators, y=rates, name=label, marker_color=color, customdata=counts,
                    text=[f"{number(value)}%" if value is not None else "" for value in rates],
                    cliponaxis=False, textposition="outside",
                    hovertemplate="%{x}<br>%{y:.1f}% · %{customdata[0]} из %{customdata[1]}<extra>%{fullData.name}</extra>")
    fig.add_scatter(x=[indicators[-1]], y=[90], name="Ориентир отправки 90%", mode="markers",
                    marker=dict(symbol="diamond", size=11, color=ORANGE), hovertemplate="Ориентир 90%<extra></extra>")
    fig.update_layout(barmode="group")
    fig.update_yaxes(title="Доля, %", range=[0, 111], tickvals=[0, 25, 50, 75, 100])
    return style(fig, 340, legend=True)


def offers_chart(counts):
    colors = [TEAL, "#b05536", "#be8256", PURPLE, "#8697ac"]
    values = [counts[state] for state in OFFER]
    fig = go.Figure(go.Bar(y=list(OFFER.values()), x=values, orientation="h", marker_color=colors,
                           text=values, textposition="outside", cliponaxis=False,
                           hovertemplate="%{y}<br>%{x} офферов<extra></extra>"))
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(title="Офферы, шт.", range=[0, max(1, max(values) * 1.28)], dtick=1 if max(values) < 8 else None)
    return style(fig)


def agent_chart(points):
    labels = [point[0] for point in points]
    counts = [point[1]["errors"] for point in points]
    failures = [failed for failed, _ in counts]
    successes = [total - failed for failed, total in counts]
    rates = [divide(*count) for count in counts]
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=.16)
    fig.add_bar(x=labels, y=successes, marker_color=TEAL, name="Черновик готов", row=1, col=1,
                text=[x or "" for x in successes], textposition="inside",
                hovertemplate="%{x}<br>%{y} задач<extra>%{fullData.name}</extra>")
    fig.add_bar(x=labels, y=failures, marker_color=ORANGE, name="Сбой", row=1, col=1,
                text=[x or "" for x in failures], textposition="inside",
                hovertemplate="%{x}<br>%{y} задач<extra>%{fullData.name}</extra>")
    fig.add_scatter(x=labels, y=rates, mode="lines+markers+text", name="Доля сбоев", line=dict(color=ORANGE, width=2),
                    text=[f"{number(rate)}%" if rate is not None else "" for rate in rates],
                    textposition="top center", hovertemplate="%{x}<br>%{y:.1f}%<extra></extra>", row=2, col=1)
    fig.add_hline(y=10, line_color=GRAY, line_dash="dash", annotation_text="Ориентир 10%",
                  annotation_position="bottom right", row=2, col=1)
    fig.update_layout(barmode="stack")
    fig.update_yaxes(title="Задачи, шт.", rangemode="tozero", row=1, col=1)
    fig.update_yaxes(title="Доля, %", range=[0, max([15, *(x + 12 for x in rates if x is not None)])],
                     row=2, col=1)
    fig.update_xaxes(type="category", tickangle=-35 if len(labels) > 9 else 0, row=2, col=1)
    return style(fig, 420, legend=True)


def reason_chart(failures):
    totals = Counter(row["cause"] for row in failures)
    causes = [cause for cause, _ in totals.most_common()]
    fig = go.Figure()
    skills = Counter(row["skill"] for row in failures)
    skill_colors = [ORANGE, PURPLE, TEAL, BLUE, GRAY, "#a88437", "#536875", "#92536c", "#438945", "#313748"]
    for (skill, _), color in zip(skills.most_common(), skill_colors):
        counts = Counter(row["cause"] for row in failures if row["skill"] == skill)
        fig.add_bar(y=[lookup(REASONS, cause) for cause in causes], x=[counts[cause] for cause in causes],
                    orientation="h", marker_color=color, name=lookup(SKILLS, skill),
                    text=[counts[cause] or "" for cause in causes], textposition="inside",
                    hovertemplate="%{y}<br>%{x} сбоев<extra>%{fullData.name}</extra>")
    fig.update_layout(barmode="stack")
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(title="Сбои, шт.", rangemode="tozero", dtick=1 if max(totals.values(), default=0) < 9 else None)
    return style(fig, 330, legend=True)


def queue_chart(queue):
    totals = Counter(row["owner"] for row in queue)
    owners = [*ROLES, *sorted(set(totals) - set(ROLES))]
    values = [totals[owner] for owner in owners]
    fig = go.Figure(go.Bar(x=[lookup(ROLES, owner) for owner in owners], y=values,
                           text=values, textposition="outside", marker_color=PURPLE, cliponaxis=False,
                           hovertemplate="%{x}<br>%{y} задач<extra></extra>"))
    fig.update_yaxes(title="Открытые задачи, шт.", range=[0, max(1, ceil(max(values) * 1.22))], dtick=1 if max(values) < 8 else None)
    return style(fig, 330)


def show_chart(title, fig, key):
    st.subheader(title)
    st.plotly_chart(fig, use_container_width=True, theme=None, key=key,
                    config={"displayModeBar": False, "responsive": True})


def load_snapshot(upload):
    data = json.load(upload)
    if data.get("schema") != 1 or data.get("mode") not in {"demo", "registry"} or not when(data.get("as_of")):
        raise ValueError("Ожидается снимок схемы v1.")
    coverage = date.fromisoformat(data["coverage_from"])
    if coverage > local_date(data["as_of"]):
        raise ValueError("Начало покрытия позже даты снимка.")
    for key in ("candidates", "jobs"):
        if not isinstance(data[key], list):
            raise ValueError("Ожидаются списки карточек и ИИ-задач.")
        required = set(DEMO[key][0])
        ids = set()
        for row in data[key]:
            if not isinstance(row, dict) or not required <= row.keys() or not isinstance(row["id"], str) or row["id"] in ids:
                raise ValueError("У записей должны быть обязательные поля и уникальные ID.")
            ids.add(row["id"])
            if row["source"] not in CHANNELS or any(
                row[field] and (not when(row[field]) or when(row[field]) > when(data["as_of"]))
                for field in required if field.endswith("_at")
            ):
                raise ValueError("Проверьте значения канала и даты.")
            if key == "jobs" and (row["status"] not in {"complete", "failed"} or not row["finished_at"]):
                raise ValueError("В журнале ожидаются завершённые задачи.")
    return data


def metric(title, value, previous=None, unit="", direction="off", help_text=None):
    delta = None if previous is None or value is None else value - previous
    diff_unit = " п. п." if unit == "%" else unit
    delta_label = None if delta is None else (("+" if delta > 0 else "−" if delta < 0 else "") + number(abs(delta)) + diff_unit)
    st.metric(title, number(value) + (unit if value is not None else ""), delta_label, delta_color=direction,
              help=help_text, border=True)


def render_journal(current, queue, sample):
    st.subheader("Журнал ИИ-задач")
    filter_col, skill_col, cause_col = st.columns(3)
    status = filter_col.selectbox("Итог задачи", ["Все", "Сбой", "Черновик готов", "Открыта ручная проверка"])
    source = queue if status == "Открыта ручная проверка" else current
    skill = skill_col.selectbox("Навык", ["Все", *sorted({row["skill"] for row in source})],
                                format_func=lambda key: key if key == "Все" else lookup(SKILLS, key))
    causes = sorted({row["cause"] for row in source if row["status"] == "failed"})
    cause = cause_col.selectbox("Причина сбоя", ["Все", *causes],
                                format_func=lambda key: key if key == "Все" else lookup(REASONS, key))
    rows = []
    for job in sorted(source, key=lambda row: when(row["finished_at"]), reverse=True):
        label = "Сбой" if job["status"] == "failed" else "Черновик готов"
        if status not in {"Все", "Открыта ручная проверка", label} or (skill != "Все" and job["skill"] != skill) or (cause != "Все" and job["cause"] != cause):
            continue
        rows.append({
            "Задача": job["id"], "Завершена, МСК": when(job["finished_at"]).strftime("%d.%m.%Y %H:%M"),
            "Этап": lookup(STAGES, job["stage"]), "Навык": lookup(SKILLS, job["skill"]), "Итог": label,
            "Причина": lookup(REASONS, job["cause"]) if job["cause"] else "—",
            "Ручная проверка": lookup(ROLES, job["owner"]) if job["manual_open"] else "—",
        })
    if rows:
        st.dataframe(rows, hide_index=True, use_container_width=True, height=min(405, 38 * (len(rows) + 1)))
    else:
        st.info("По выбранным фильтрам задач нет.")
    visible_incidents = {item["Задача"] for item in rows if item["Итог"] == "Сбой"}
    incidents = {row["id"]: row for row in source if row["id"] in visible_incidents}
    if incidents:
        ids = list(incidents)
        chosen = st.selectbox("Запись для разбора", ids, index=ids.index(sample) if sample in ids else 0)
        job = incidents[chosen]
        st.markdown(f"**{lookup(REASONS, job['cause'])} · {lookup(ROLES, job['owner'])}**")
        st.write(NEXT_STEPS.get(job["cause"], NEXT_STEPS["unknown"]))


def render_economics():
    st.subheader("Экономика автоматизации отбора")
    st.caption("Учебный прогноз при одинаковом потоке AS-IS и TO-BE. Двенадцать месяцев расчёта предполагают регулярный подбор по нескольким последовательным вакансиям.")
    templates = dict(SCENARIOS)
    presets = list(templates)
    scenario = st.radio("Сценарий", presets, horizontal=True)
    selected = templates[scenario]
    with st.expander("Изменить допущения"):
        volume, exceptions, contract = st.columns(3)
        monthly_cards = volume.number_input("Новых карточек / мес.", min_value=1, max_value=10000,
                                            value=selected.monthly_cards, step=10, key=f"economics-volume-{scenario}")
        exception_rate = exceptions.slider("Исключения, %", 0, 100, round(100 * selected.exception_rate),
                                            key=f"economics-exceptions-{scenario}") / 100
        cancellable_hours = contract.number_input("Оплачиваемые часы подряда к отмене / мес.", min_value=0.0,
                                                  value=float(selected.cancellable_hours), step=1.0, key=f"economics-contract-{scenario}",
                                                  help="Укажите часы, за которые команда действительно перестанет платить. Параметр влияет на денежный эффект, а трудозатраты рассчитываются по операциям.")
        coord, expert, supplier = st.columns(3)
        coordinator_rate = coord.number_input("Оценка часа координатора, ₽", min_value=0, value=selected.coordinator_rate, step=100)
        expert_rate = expert.number_input("Оценка часа эксперта, ₽", min_value=0, value=selected.expert_rate, step=100)
        contractor_rate = supplier.number_input("Ставка подрядчика, ₽/ч", min_value=0, value=selected.contractor_rate, step=100)
        fixed, marginal, startup = st.columns(3)
        monthly_fixed = fixed.number_input("Постоянные расходы, ₽/мес.", min_value=0, value=selected.monthly_fixed, step=500)
        per_card_cost = marginal.number_input("Расходы на карточку, ₽", min_value=0, value=selected.per_card_cost, step=10)
        startup_cost = startup.number_input("Разовый запуск, ₽", min_value=0, value=selected.startup_cost, step=1000)
    params = replace(BASE, monthly_cards=monthly_cards, exception_rate=exception_rate,
                     coordinator_rate=coordinator_rate, expert_rate=expert_rate, cancellable_hours=cancellable_hours,
                     contractor_rate=contractor_rate, monthly_fixed=monthly_fixed, per_card_cost=per_card_cost,
                     startup_cost=startup_cost)
    result = estimate(params)
    cols = st.columns(4)
    with cols[0]:
        metric("Высвобождается в месяц", result["released_hours"], unit=" ч")
    with cols[1]:
        metric("Чистый денежный эффект / мес.", result["net"], unit=" ₽")
    with cols[2]:
        metric("Денежный ROI за 12 месяцев", result["roi"], unit="%")
    with cols[3]:
        metric("Срок окупаемости", result["payback"], unit=" мес.",
               help_text="Окупаемость возможна при положительном чистом денежном эффекте в месяц.")
    st.caption(f"Пять операций · {number(result['before_hours'])} → {number(result['after_hours'])} ч/мес. "
               f"Высвобождается {number(result['coordinator_hours'])} ч координатора и "
               f"{number(result['expert_hours'])} ч эксперта. Всего {number(result['capacity_value'])} ₽/мес. в оценке рабочего времени.")
    st.caption(f"В денежный эффект входят {number(result['contract_cut'])} ч/мес. отменяемого подряда. "
               f"Оценка оставшегося рабочего времени — {number(result['remaining_capacity_value'])} ₽/мес.")

    left, right = st.columns(2)
    with left:
        names = ["Регистрация и дубли", "Скрининг", "Комплект и передача", "Техревью", "Закрытие"]
        labor = go.Figure()
        for label, field, color in (("AS-IS", "before_hours", "#9cacc3"), ("TO-BE", "after_hours", TEAL)):
            values = [item[field] for item in result["labor"]]
            labor.add_bar(y=names, x=values, name=label, orientation="h", marker_color=color,
                          text=[number(value) for value in values], textposition="outside", cliponaxis=False,
                          hovertemplate="%{y}<br>%{x:.1f} ч/мес.<extra>%{fullData.name}</extra>")
        labor.update_layout(barmode="group")
        labor.update_yaxes(autorange="reversed")
        labor.update_xaxes(title="Человеко-часы / мес.", rangemode="tozero")
        show_chart("Ручная нагрузка по этапам", style(labor, 345, legend=True, right=45), "roi-load")
    with right:
        months = list(range(13))
        cash = go.Figure(go.Scatter(x=months, y=[month * result["net"] - params.startup_cost for month in months],
                                    mode="lines+markers", marker_color=TEAL if result["net"] > 0 else ORANGE,
                                    line_width=3, hovertemplate="Месяц %{x}<br>%{y:,.0f} ₽<extra></extra>"))
        cash.add_hline(y=0, line_dash="dash", line_color=GRAY)
        cash.update_xaxes(title="Месяц после запуска", range=[0, 12], dtick=2)
        cash.update_yaxes(title="Накопленный денежный эффект, ₽")
        show_chart("Окупаемость за 12 месяцев", style(cash, 345), "roi-cash")

    costs = st.columns(4)
    costs[0].write(f"**Сокращаемый подряд**\n\n{number(result['gross'])} ₽/мес.")
    costs[1].write(f"**Эксплуатация**\n\n{number(result['operating'])} ₽/мес.")
    costs[2].write(f"**Чистый эффект за 12 мес.**\n\n{number(result['net_year'])} ₽")
    costs[3].write(f"**Изменяемые расходы на карточку**\n\n"
                   f"{number(result['cash_before_card'])} → {number(result['cash_after_card'])} ₽")
    with st.expander("Расчёт по операциям"):
        st.dataframe([
            {
                "Операция": row["operation"].name, "Роль": row["operation"].role,
                "Объём / мес.": round(row["volume"], 2), "AS-IS, мин": row["operation"].before_minutes,
                "TO-BE типовой, мин": row["operation"].typical_minutes,
                "TO-BE исключение, мин": row["operation"].exception_minutes,
                "Экономия, ч/мес.": round(row["hours_saved"], 2),
            }
            for row in result["labor"]
        ], hide_index=True, use_container_width=True)
    with st.expander("Проверка в пилоте"):
        st.markdown(
            "- Активное рабочее время фиксируем по операциям отдельно от календарного ожидания.\n"
            "- Для черновиков скрининга и ревью измеряем долю валидных результатов за 15 минут. Учебная цель ≥ 90%.\n"
            "- Отдельно сверяем долю черновиков с существенной правкой, цель ≤ 10%, и долю решений с человеческим подтверждением, цель 100%.\n"
            "- В денежный расчёт подставляем фактические расходы на сервисы и сокращённые оплачиваемые часы по договору подрядчика."
        )

    st.subheader("Тестовый замер поздних этапов")
    timing_sheet = Path(__file__).with_name("late-stage-timing.html")
    if timing_sheet.is_file():
        st.download_button("Скачать лист хронометража", timing_sheet.read_bytes(),
                           file_name=timing_sheet.name, mime="text/html")
    uploaded = st.file_uploader("Загрузить результат хронометража JSON", type="json", key="late-stage-import")
    if uploaded is None:
        st.caption("Хронометраж добавляет вопросы и протокол интервью, решение руководителя, согласование и обработку оффера. Используйте автономный лист из комплекта.")
        return
    try:
        measured = summarize_late_stage(json.loads(uploaded.getvalue()))
    except (KeyError, TypeError, ValueError, OverflowError):
        st.error("Не удалось прочитать результат. Загрузите JSON из листа хронометража с четырьмя заполненными парами.")
        return
    st.caption("Один пробный маршрут, n = 1. Данные служат для оценки нагрузки. Денежный ROI определяется подтверждёнными платежами.")
    st.dataframe([
        {"Операция": label, "Роль": role, "AS-IS, мин": measured["rows"][key][0],
         "TO-BE, мин": measured["rows"][key][1], "Раз в месяц": measured["rows"][key][2]}
        for key, (label, role) in LATE_OPERATIONS.items()
    ], hide_index=True, use_container_width=True)
    call_kind = "замер звонка" if measured["duration_source"] == "observed" else "плановый слот n8n"
    st.write(f"**Тестовый маршрут:** {number(measured['per_route_before'])} → "
             f"{number(measured['per_route_after'])} чел.-мин. "
             f"Из них {number(measured['live'])} чел.-мин. на само интервью ({call_kind}).")
    before, after = measured["monthly_before"], measured["monthly_after"]
    if before is not None:
        st.write(f"**Поздние этапы за месяц:** {number(before)} → {number(after)} чел.-ч. "
                 f"Разница {number(before-after)} чел.-ч.")
        if measured["monthly_intakes"] == params.monthly_cards:
            before += result["before_hours"]
            after += result["after_hours"]
            st.write(f"**Сумма пяти операций модели и четырёх операций прогона:** "
                     f"{number(before)} → {number(after)} чел.-ч/мес. "
                     f"Разница {number(before-after)} чел.-ч/мес.")
        else:
            st.caption("Для сложения двух блоков укажите один и тот же месячный поток в листе хронометража и в модели.")


def main():
    st.set_page_config(page_title="Отбор в AI-команду · Метрики", page_icon="📊", layout="wide")
    st.markdown("""<style>
    .block-container{max-width:1440px;padding:3.25rem 3rem 2.5rem}
    [data-testid="stMetricValue"]{font-variant-numeric:tabular-nums}
    [data-testid="stMetricLabel"] p{font-size:.92rem}
    [data-testid="stMetric"]{background:#f6f9fc}
    .report-caption{color:#42576e;font-size:.92rem;margin:0 0 .9rem}
    .demo-tag{display:inline-block;background:#fff0d3;color:#73480d;padding:.24rem .65rem;border-radius:.3rem;font-size:.83rem;font-weight:650}
    @media(max-width:700px){.block-container{padding:2.5rem 1rem}}
    </style>""", unsafe_allow_html=True)
    data = DEMO
    if getenv("DASHBOARD_LOCAL_IMPORT") == "1":
        uploaded = st.sidebar.file_uploader("Локальный снимок JSON", type="json")
        if uploaded is not None:
            try:
                data = load_snapshot(uploaded)
            except (AttributeError, TypeError, KeyError, ValueError):
                st.sidebar.error("Формат снимка не распознан. Показаны демонстрационные данные.")
    as_of = when(data["as_of"])
    coverage = date.fromisoformat(data["coverage_from"])
    default = (DEMO_START, DEMO_END) if data is DEMO else (max(coverage, as_of.date() - 13 * DAY), as_of.date())
    st.title("Отбор кандидатов в AI-команду")
    badge = "Демонстрационные данные" if data["mode"] == "demo" else "Снимок реестра"
    st.markdown(f'<p class="report-caption">Frontend-разработчик LOM AI &nbsp;·&nbsp; <span class="demo-tag">{badge}</span>'
                f' &nbsp;·&nbsp; {as_of:%d.%m.%Y, %H:%M} МСК</p>', unsafe_allow_html=True)
    dates, channels_col, granularity = st.columns([1.15, 1.50, 1])
    chosen = dates.date_input("Период, МСК", value=default, min_value=coverage, max_value=as_of.date(),
                              format="DD.MM.YYYY", key=f"dates-{data['as_of']}-{data['mode']}")
    channels = channels_col.multiselect("Канал отклика", [key for key in CHANNELS if key],
                                       format_func=CHANNELS.get, placeholder="Все каналы")
    group = granularity.selectbox("Шаг динамики", ["По неделям", "По дням"])
    if len(chosen) != 2:
        st.info("Выберите дату окончания периода.")
        st.stop()
    start, end = chosen
    if group == "По дням" and (end - start).days > 41:
        st.info("Для периода длиннее 42 дней применяется недельный шаг.")
        group = "По неделям"
    length = end - start + DAY
    previous_start, previous_end = start - length, start - DAY
    comparable = previous_start >= coverage
    st.caption(f"{period_label(start, end)} · сравнение {period_label(previous_start, previous_end)}"
               if comparable else f"{period_label(start, end)} · история предыдущего периода неполная")
    cards = [row for row in data["candidates"] if not channels or row["source"] in channels]
    jobs = [row for row in data["jobs"] if not channels or row["source"] in channels]
    cohort = [row for row in cards if in_period(row["created_at"], start, end)]
    finished = [row for row in jobs if in_period(row["finished_at"], start, end)]
    failures = [row for row in finished if row["status"] == "failed"]
    queue = [row for row in jobs if row["manual_open"]]
    current = summarize(cohort, finished)
    previous = metrics_in(cards, jobs, previous_start, previous_end) if comparable else None
    points = buckets(cards, jobs, start, end, weekly=group == "По неделям")
    previous_rate = lambda key: divide(*previous[key]) if previous else None
    for col, spec in zip(st.columns(5), (
        ("Карточки", current["count"], previous["count"] if previous else None, "", "off"),
        ("Скрининг", current["screen"], previous["screen"] if previous else None, " ч", "inverse"),
        ("Сдано тестовое", divide(*current["tests"]), previous_rate("tests"), "%", "normal"),
        ("Оффер принят", divide(*current["offers"]), previous_rate("offers"), "%", "normal"),
        ("Закрытие с отправкой", divide(*current["closure"]), previous_rate("closure"), "%", "normal"),
    )):
        with col:
            metric(*spec)
    overview, quality, ai, economy = st.tabs(["Поток и воронка", "Скорость и исходы", "Сбои ИИ", "Экономика и ROI"])
    with overview:
        left, right = st.columns([1.13, 1])
        with left:
            show_chart("Новые карточки по каналам", intake_chart(points, channels or CHANNELS.keys()), "intake")
        with right:
            show_chart("Воронка когорты", funnel_chart(cohort), "funnel")
            st.caption("Подписи показывают число карточек и долю от зарегистрированных.")
    with quality:
        left, right = st.columns(2)
        with left:
            show_chart("Медиана времени скрининга", screening_chart(points), "screen")
        with right:
            show_chart("Распределение времени скрининга",
                       screening_distribution(current["hours"], previous["hours"] if previous else None), "distribution")
        left, right = st.columns([1.13, 1])
        with left:
            show_chart("Сравнение долей по периодам", outcomes_chart(current, previous), "outcomes")
            st.caption("Подсказка на столбце показывает числитель и знаменатель. Ориентир 90% относится к отправке при закрытии.")
        with right:
            show_chart("Исходы последних отправленных офферов", offers_chart(current["offer_breakdown"]), "offers")
    with ai:
        metric_cols = st.columns(3)
        with metric_cols[0]:
            metric("Доля сбоев ИИ", divide(*current["errors"]), previous_rate("errors"), "%", "inverse")
        with metric_cols[1]:
            metric("Сбои за период", len(failures), previous["errors"][0] if previous else None, direction="inverse")
        with metric_cols[2]:
            metric("Открыта ручная проверка", len(queue), help_text="На дату снимка по выбранным каналам, за все даты.")
        show_chart("Завершённые ИИ-задачи и доля сбоев", agent_chart(points), "agent")
        left, right = st.columns(2)
        with left:
            if failures:
                show_chart("Причины сбоев по навыкам", reason_chart(failures), "reasons")
            else:
                st.subheader("Причины сбоев по навыкам")
                st.info("В выбранном периоде сбоев нет.")
        with right:
            show_chart("Очередь ручной проверки по ролям", queue_chart(queue), "queue")
            st.caption("Состояние на момент снимка. Даты фильтра на очередь не влияют.")
        repeated = [(key, n) for key, n in Counter((row["skill"], row["cause"]) for row in failures).most_common() if n >= 2]
        if repeated:
            st.markdown("**Повторяющиеся сбои**")
            st.write(" · ".join(f"{lookup(SKILLS, sk)}, {lookup(REASONS, cause).lower()} — {n} сб."
                               for (sk, cause), n in repeated))
        render_journal(finished, queue, "AI-070" if data is DEMO else None)
    with economy:
        render_economics()
    with st.expander("Правила расчёта"):
        st.markdown(
            "- Отбор привязан к дате регистрации карточки, воронка и исходы — к состоянию на дату снимка.\n"
            "- Медиана скрининга считается по карточкам с валидным началом и решением. Доли считаются по исходам с известным знаменателем.\n"
            "- Ошибки ИИ учитываются по дате завершения. В доле сбоев знаменатель — черновики со статусом complete или failed.\n"
            "- Сравнение использует предыдущий интервал той же длины. Цели 36 ч, 90% и 10% — ориентиры пилота."
        )
        document = Path(__file__).with_name("business-metrics.docx")
        if document.is_file():
            st.download_button("Скачать описание метрик DOCX", document.read_bytes(),
                               file_name=document.name, mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document")


if __name__ == "__main__":
    main()
