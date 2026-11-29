import sys
from pathlib import Path
import unittest

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from bot.pptx_generator import generate_presentation, THEMES
from bot.ai_service import validate_presentation_data, AIServiceError, generate_local_fallback

class TestPresentationBot(unittest.TestCase):
    def setUp(self):
        self.output_dir = BASE_DIR / "tests" / "output"
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def test_validation_valid_data(self):
        valid = {
            "title": "Тестовая презентация",
            "subtitle": "Подзаголовок",
            "slides": [
                {"title": "Слайд 1", "bullets": ["Пункт 1", "Пункт 2"]}
            ]
        }
        res = validate_presentation_data(valid)
        self.assertEqual(res["title"], "Тестовая презентация")

    def test_validation_missing_fields(self):
        invalid_cases = [
            {},
            {"title": "Без слайдов"},
            {"title": "Пустые слайды", "slides": []},
            {"title": "Слайд без title", "slides": [{"bullets": ["A"]}]},
            {"title": "Слайд без bullets", "slides": [{"title": "A"}]},
        ]
        for case in invalid_cases:
            with self.assertRaises(AIServiceError):
                validate_presentation_data(case)

    def test_generation_all_three_styles(self):
        data = generate_local_fallback("Компьютерные сети и протоколы передачи данных", 3)
        for style_id in ["academic", "tech", "minimal"]:
            out_file = self.output_dir / f"test_{style_id}.pptx"
            generate_presentation(data, style_id=style_id, output_path=out_file)
            self.assertTrue(out_file.exists(), f"Файл {out_file} не был создан")
            self.assertGreater(out_file.stat().st_size, 1000, f"Файл {out_file} слишком мал")

    def test_long_title_and_large_bullet_list(self):
        """Проверка чтения длинных заголовков и списков без вылета"""
        data = {
            "title": "Очень длинный академический заголовок презентации, который должен автоматически адаптироваться под допустимые границы слайда",
            "subtitle": "Развёрнутый подзаголовок с дополнительными пояснениями и контекстом исследования",
            "slides": [
                {
                    "title": "Сверхдлинный заголовок отдельного слайда с перечислением факторов риска и условий выполнения поставленной задачи",
                    "bullets": [
                        "Первый подробный тезис с обширным объяснением концепции, формулировкой проблемы и приведением конкретных примеров из образовательной практики.",
                        "Второй тезис, содержащий комплексную оценку влияния внешних факторов на скорость и качество освоения материала студентами.",
                        "Третий тезис с перечислением методологических ограничений и способов их нивелирования в реальных условиях.",
                        "Четвёртый тезис с рекомендациями по дальнейшему исследованию и практическому применению полученных результатов.",
                        "Пятый тезис для проверки поведения компоновки при наличии пяти и более пунктов в списке на одном слайде.",
                        "Шестой тезис, гарантирующий проверку автоматического масштабирования шрифта и интервалов."
                    ]
                }
            ]
        }
        for style_id in ["academic", "tech", "minimal"]:
            out_file = self.output_dir / f"test_long_{style_id}.pptx"
            generate_presentation(data, style_id=style_id, output_path=out_file)
            self.assertTrue(out_file.exists())

if __name__ == "__main__":
    unittest.main()
