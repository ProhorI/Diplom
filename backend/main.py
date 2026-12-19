"""Локальный API учебного проекта GEOATLAS.

Это справочный API на основе встроенного каталога, а не LLM/RAG.
Для запуска: uvicorn main:app --reload --host 127.0.0.1 --port 8000
"""
from __future__ import annotations

from typing import Any

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="GEOATLAS API",
    description="API учебного электронного геофизического атласа",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

METHODS: list[dict[str, Any]] = [
    {
        "id": 1,
        "name": "Гравиразведка",
        "description": "Метод изучения гравитационного поля Земли по изменениям ускорения свободного падения, связанным с распределением плотности горных пород.",
        "physics": "Основана на законе всемирного тяготения Ньютона; анализируются аномалии поля силы тяжести.",
        "equipment": "Гравиметры и GNSS-приёмники для координатной привязки.",
        "application": "Изучение глубинного строения, картирование фундамента, поиски и оценка перспектив нефтегазоносных структур.",
        "pros": "Региональный охват и возможность изучать глубинные неоднородности.",
        "cons": "Неоднозначность интерпретации и необходимость учитывать влияние рельефа и плотности пород.",
    },
    {
        "id": 2,
        "name": "Магниторазведка",
        "description": "Метод изучения магнитного поля Земли и его аномалий, обусловленных магнитными свойствами горных пород.",
        "physics": "Основана на измерении геомагнитного поля и вариаций намагниченности пород.",
        "equipment": "Протонные, квантовые и другие магнитометры; аэромагнитные комплексы.",
        "application": "Картирование геологических структур, изучение фундамента и поиск магнитных руд.",
        "pros": "Высокая производительность, особенно при аэросъёмке.",
        "cons": "Влияние техногенных магнитных помех и неоднозначность интерпретации.",
    },
    {
        "id": 3,
        "name": "Сейсморазведка",
        "description": "Метод изучения геологического строения по распространению и отражению упругих волн в земной коре.",
        "physics": "Анализируются времена пробега, скорости и характеристики отражённых и преломлённых упругих волн.",
        "equipment": "Сейсмостанции, геофоны или донные датчики, вибрационные либо иные источники возбуждения.",
        "application": "Детальное изучение осадочного чехла, выявление структур и поиски залежей нефти и газа.",
        "pros": "Высокая детальность изображения геологического разреза.",
        "cons": "Высокая стоимость полевых работ и сложность обработки и интерпретации.",
    },
    {
        "id": 4,
        "name": "Электроразведка",
        "description": "Группа методов изучения электрических свойств горных пород по естественным или искусственно создаваемым электрическим и электромагнитным полям.",
        "physics": "Изучаются удельное электрическое сопротивление, поляризуемость и электромагнитные характеристики среды.",
        "equipment": "Электроразведочные станции, генераторы, электроды, приёмные линии и датчики.",
        "application": "Поиск подземных вод и руд, изучение геоэлектрического строения и зон нарушений.",
        "pros": "Разнообразие методик и чувствительность к электрическим свойствам среды.",
        "cons": "Ограничения по глубинности для отдельных методик и влияние промышленных помех.",
    },
]

@app.get("/")
def read_root() -> dict[str, str]:
    return {"message": "GEOATLAS API работает", "docs": "/docs"}

@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "GEOATLAS API"}

@app.get("/api/methods")
def get_methods() -> list[dict[str, Any]]:
    return METHODS

@app.get("/api/search")
def search(q: str = Query(default="", min_length=1, max_length=200)) -> dict[str, Any]:
    needle = q.casefold().replace("ё", "е")
    found = [
        method for method in METHODS
        if needle in " ".join(str(value) for value in method.values()).casefold().replace("ё", "е")
    ]
    return {"query": q, "count": len(found), "results": found}

@app.get("/api/ask")
def ask(q: str = Query(default="", min_length=1, max_length=1000)) -> dict[str, str]:
    needle = q.casefold().replace("ё", "е")
    matched = next(
        (method for method in METHODS if method["name"].casefold().replace("ё", "е") in needle),
        None,
    )
    if matched is None:
        keywords = {
            "грави": METHODS[0], "тяжест": METHODS[0], "магнит": METHODS[1],
            "сейсм": METHODS[2], "упруг": METHODS[2], "электро": METHODS[3],
            "сопротивлен": METHODS[3],
        }
        matched = next((method for key, method in keywords.items() if key in needle), None)
    if matched:
        answer = (
            f"{matched['name']}. {matched['description']} "
            f"Физическая основа: {matched['physics']} "
            f"Оборудование: {matched['equipment']} "
            f"Применение: {matched['application']} "
            f"Преимущества: {matched['pros']} Ограничения: {matched['cons']}"
        )
        return {"answer": answer, "source": "local_catalog"}
    if any(word in needle for word in ("карта", "слой", "атлас", "pdf")):
        return {
            "answer": "В атласе доступны слои: граница РФ, Тюменская область, нефтегазоносные области, нефтегазоносные районы и геофизическая изученность. В разделе «Геоатлас» размещены PDF-карты гравитационного и магнитного полей.",
            "source": "project_help",
        }
    return {
        "answer": "В локальной базе доступны сведения о гравиразведке, магниторазведке, сейсморазведке и электроразведке. Задайте вопрос о конкретном методе, его физической основе, оборудовании или применении. Это справочный алгоритм, не языковая модель.",
        "source": "local_catalog",
    }
