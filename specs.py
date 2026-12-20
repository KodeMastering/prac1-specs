"""Спецификации модуля аварийной диагностики скважины (Вариант Б)."""

W_CRITICAL: float = 85.0
W_EXTREME: float = 98.0
DP_MIN_ACTIVE: float = 0.5
J_NORM_DEFAULT: float = 5.0  # Индивидуальный J_norm для N = 14


def validate_telemetry(q_liq: float, w_pct: float, p_res: float, p_bhp: float) -> bool:
    """Проверяет, что все 4 датчика находятся в допустимых физических границах.

    Args:
        q_liq (float): Дебит жидкости (0..1000 м3/сут).
        w_pct (float): Обводнённость (0..100 %).
        p_res (float): Пластовое давление (5..60 МПа).
        p_bhp (float): Забойное давление (1..60 МПа).

    Returns:
        bool: True, если все показатели в норме, иначе False.
    """
    ...


def calc_hydraulics(q_liq: float, p_res: float, p_bhp: float) -> tuple[float, float]:
    """Считает депрессию dP = p_res - p_bhp и продуктивность J = q_liq / dP.

    Если dP <= 0, то J принимается равным 0.0 (защита от деления на ноль).

    Args:
        q_liq (float): Дебит жидкости, м3/сут.
        p_res (float): Пластовое давление, МПа.
        p_bhp (float): Забойное давление, МПа.

    Returns:
        tuple[float, float]: Пара чисел (dP, J).
    """
    drawdown = p_res - p_bhp
    if drawdown <= 0.0:
        return drawdown, 0.0
    prod_index = q_liq / drawdown
    return drawdown, prod_index


def determine_status_code(
    drawdown: float, w_pct: float, prod_index: float, j_norm: float = J_NORM_DEFAULT
) -> str:
    """Определяет код состояния скважины по приоритетной цепочке условий.

    Правила приоритета:
        - drawdown < 0.0 -> 'BLOWOUT'
        - drawdown <= 0.5 -> 'IDLE'
        - w_pct >= 98.0 -> 'CRITICAL_WATER' (экстренное условие, раньше проверки на 85%)
        - w_pct >= 85.0 -> 'WATERED'
        - prod_index < j_norm -> 'CLOGGED'
        - иначе -> 'NORMAL'

    Args:
        drawdown (float): Депрессия dP, МПа.
        w_pct (float): Обводнённость W, %.
        prod_index (float): Коэффициент продуктивности J.
        j_norm (float): Нормативный коэффициент J_norm.

    Returns:
        str: Код состояния ('BLOWOUT', 'IDLE', 'CRITICAL_WATER', 'WATERED', 'CLOGGED' или 'NORMAL').
    """
    if drawdown < 0.0:
        return "BLOWOUT"
    elif drawdown <= DP_MIN_ACTIVE:
        return "IDLE"
    elif w_pct >= W_EXTREME:
        return "CRITICAL_WATER"
    elif w_pct >= W_CRITICAL:
        return "WATERED"
    elif prod_index < j_norm:
        return "CLOGGED"
    else:
        return "NORMAL"


def route_dispatcher_action(status_code: str) -> str:
    """Переводит код состояния в текстовую команду диспетчеру через match-case.

    Args:
        status_code (str): Код состояния скважины.

    Returns:
        str: Текст команды для диспетчера.
    """
    ...


if __name__ == "__main__":
    # Индивидуальные исходные данные (Вариант Б, N = 14):
    q_liq = 96.0
    w_pct = 62.0
    p_res = 29.0
    p_bhp = 19.6

    # Челлендж 1: расчёт dP и J оживлённой функцией calc_hydraulics
    my_dp, my_j = calc_hydraulics(q_liq, p_res, p_bhp)
    code = determine_status_code(my_dp, w_pct, my_j)
    print(
        f"Вход: dP={my_dp:.2f} МПа, W={w_pct:.1f}%, J={my_j:.2f} "
        f"(норматив J_norm={J_NORM_DEFAULT}) -> Код: {code}"
    )

    # Челлендж 2: проверка экстренного условия W >= 98.0%
    code_critical = determine_status_code(my_dp, 98.5, my_j)
    print(
        f"Проверка Челленджа 2 (W=98.5%): dP={my_dp:.2f} МПа, W=98.5%, "
        f"J={my_j:.2f} -> Код: {code_critical}"
    )

    # Челлендж 1: вызов встроенной справки по docstring функции calc_hydraulics
    help(calc_hydraulics)
