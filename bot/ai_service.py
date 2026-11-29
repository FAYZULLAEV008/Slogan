import json
import logging
import aiohttp
from typing import Any, Dict, List
from bot import config

logger = logging.getLogger(__name__)

class AIServiceError(Exception):
    """Базовое исключение сервиса генерации текста"""
    pass

def validate_presentation_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """Проверяет наличие обязательных полей для генератора презентаций"""
    if not isinstance(data, dict):
        raise AIServiceError("Ответ AI не является словарём")
    
    if "title" not in data or not isinstance(data["title"], str):
        raise AIServiceError("Отсутствует обязательное поле 'title' в данных презентации")
    
    if "slides" not in data or not isinstance(data["slides"], list):
        raise AIServiceError("Отсутствует список слайдов 'slides'")
    
    if len(data["slides"]) == 0:
        raise AIServiceError("Список слайдов пуст")
    
    for idx, slide in enumerate(data["slides"], 1):
        if not isinstance(slide, dict):
            raise AIServiceError(f"Слайд #{idx} имеет некорректный формат")
        if "title" not in slide:
            raise AIServiceError(f"Слайд #{idx} не содержит заголовка 'title'")
        if "bullets" not in slide or not isinstance(slide["bullets"], list):
            raise AIServiceError(f"Слайд #{idx} не содержит списка тезисов 'bullets'")
    
    return data

def generate_local_fallback(topic: str, slides_count: int, language: str = "ru") -> Dict[str, Any]:
    """
    Резервный генератор качественной структуры презентации.
    Используется для локального тестирования и при временном отсутствии внешнего AI API.
    """
    return {
        "title": topic.strip().capitalize(),
        "subtitle": "Учебный обзор и ключевые аспекты темы",
        "slides": [
            {
                "title": f"Введение в тему: {topic[:40]}",
                "bullets": [
                    f"Актуальность и значение темы «{topic}» в современном контексте.",
                    "Цели и задачи настоящего учебного исследования.",
                    "Базовые термины, определения и понятийный аппарат.",
                    "Краткая историческая справка и предпосылки формирования направления."
                ]
            },
            {
                "title": "Теоретические основы и концепции",
                "bullets": [
                    "Ключевые принципы функционирования и теоретические модели.",
                    "Классификация основных подходов и методологий.",
                    "Взаимосвязь базовых элементов и структуры системы.",
                    "Анализ ключевых факторов, влияющих на развитие предметной области."
                ]
            },
            {
                "title": "Практическое применение и кейсы",
                "bullets": [
                    "Примеры реального внедрения и практического использования.",
                    "Эффективные сценарии решения прикладных задач.",
                    "Сравнение традиционных и современных практик реализации.",
                    "Оценка результатов и преимуществ на практике."
                ]
            },
            {
                "title": "Проблемы, вызовы и пути решения",
                "bullets": [
                    "Существующие ограничения, технологические и методологические барьеры.",
                    "Анализ типичных ошибок и рисков при реализации.",
                    "Перспективные инструменты для преодоления возникающих трудностей.",
                    "Рекомендации по оптимизации рабочих процессов."
                ]
            },
            {
                "title": "Заключение и выводы",
                "bullets": [
                    "Итоги рассмотрения ключевых аспектов представленной темы.",
                    "Главные выводы для закрепления учебного материала.",
                    "Векторы дальнейшего развития и будущие тенденции.",
                    "Ответы на вопросы и список рекомендованных источников."
                ]
            }
        ][:slides_count]
    }

async def generate_presentation_content(topic: str, slides_count: int = 5, language: str = "ru") -> Dict[str, Any]:
    """
    Генерирует структурированное содержание презентации через AI провайдера.
    """
    # Если API ключ не задан, используем качественный локальный генератор
    if not config.OPENAI_API_KEY:
        logger.info("OPENAI_API_KEY не установлен. Используется локальный генератор структуры.")
        return validate_presentation_data(generate_local_fallback(topic, slides_count, language))

    prompt = f"""
Ты — профессиональный методист и составитель учебных презентаций.
Создай подробную структуру презентации на тему: "{topic}".
Язык: {language}.
Количество слайдов с содержанием (без титульного): {slides_count}.

Верни строго валидный JSON следующей схемы:
{{
  "title": "Ёмкий заголовок презентации",
  "subtitle": "Понятный подзаголовок",
  "slides": [
    {{
      "title": "Название слайда",
      "bullets": [
        "Тезис 1 (развёрнутый, понятный факт или мысль)",
        "Тезис 2",
        "Тезис 3",
        "Тезис 4"
      ]
    }}
  ]
}}
В ответе не должно быть никакого текста вне JSON.
"""

    headers = {
        "Authorization": f"Bearer {config.OPENAI_API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": config.OPENAI_MODEL,
        "messages": [
            {"role": "system", "content": "You are a professional educational slide deck generator. You respond exclusively in valid JSON."},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.7,
        "response_format": {"type": "json_object"}
    }

    try:
        timeout = aiohttp.ClientTimeout(total=45)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(f"{config.OPENAI_BASE_URL.rstrip('/')}/chat/completions", headers=headers, json=payload) as resp:
                if resp.status != 200:
                    error_text = await resp.text()
                    logger.error(f"Ошибка вызова AI API: {resp.status} - {error_text}")
                    raise AIServiceError(f"AI API вернул статус {resp.status}")
                
                result = await resp.json()
                content = result["choices"][0]["message"]["content"]
                parsed = json.loads(content)
                return validate_presentation_data(parsed)
                
    except (aiohttp.ClientError, TimeoutError) as e:
        logger.error(f"Сетевая ошибка при обращении к AI: {e}")
        raise AIServiceError("Превышено время ожидания ответа AI или ошибка сети")
    except json.JSONDecodeError as e:
        logger.error(f"Ошибка парсинга JSON ответа AI: {e}")
        raise AIServiceError("AI вернул некорректный формат данных")
    except Exception as e:
        logger.error(f"Непредвиденная ошибка AI сервиса: {e}")
        raise AIServiceError(str(e))
