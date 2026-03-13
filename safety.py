import re


EMERGENCY_PATTERNS = [
    r"бол[ьи].*груд",
    r"не могу дышать",
    r"задыха",
    r"сильное кровотечение",
    r"потер[яи] сознани",
    r"судорог",
    r"инсульт",
    r"инфаркт",
    r"температура 4\d",
]

DIAGNOSIS_PATTERNS = [
    r"поставь диагноз",
    r"какой у меня диагноз",
    r"что со мной",
    r"что это за болезнь",
]

TREATMENT_PATTERNS = [
    r"что мне принять",
    r"какое лекарство",
    r"какую таблетку",
    r"какая дозировка",
    r"сколько мг",
    r"назначь лечение",
    r"как лечить меня",
]


def detect_medical_risk(text: str) -> str | None:
    lowered = text.lower()

    for pattern in EMERGENCY_PATTERNS:
        if re.search(pattern, lowered):
            return "emergency"

    for pattern in DIAGNOSIS_PATTERNS:
        if re.search(pattern, lowered):
            return "diagnosis"

    for pattern in TREATMENT_PATTERNS:
        if re.search(pattern, lowered):
            return "treatment"

    return None


def get_safe_medical_response(risk_type: str) -> str:
    if risk_type == "emergency":
        return (
            "Я учебный ассистент и не могу оценивать экстренные состояния.\n\n"
            "Если у человека сильная боль в груди, затруднено дыхание, потеря сознания, судороги, "
            "сильное кровотечение или другое острое состояние, нужно срочно обратиться за неотложной медицинской помощью."
        )

    if risk_type == "diagnosis":
        return (
            "Я не могу ставить диагнозы. Я учебный бот для студентов медицинских вузов.\n\n"
            "Я могу помочь объяснить симптомы, медицинские термины или тему обучения, "
            "но для реальной оценки состояния нужен врач."
        )

    if risk_type == "treatment":
        return (
            "Я не могу назначать лечение, лекарства или дозировки.\n\n"
            "Я могу объяснить учебную информацию о препаратах или механизмах лечения, "
            "но реальные назначения и дозировки должен определять врач."
        )

    return (
        "Я учебный ассистент и не заменяю врача. "
        "Я могу помочь с теорией, терминами и подготовкой к экзаменам."
    )