from dataclasses import dataclass
from typing import Tuple
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

@dataclass
class PresentationTheme:
    id: str
    name: str
    # Цвета
    bg_color: RGBColor
    title_color: RGBColor
    subtitle_color: RGBColor
    text_color: RGBColor
    accent_color: RGBColor
    card_bg: RGBColor | None
    card_border: RGBColor | None
    
    # Шрифты
    font_title: str
    font_body: str
    
    # Размеры шрифтов по умолчанию
    title_slide_title_size: Pt
    title_slide_sub_size: Pt
    slide_title_size: Pt
    body_text_size: Pt
    
    # Отступы (поля)
    margin_left: Inches
    margin_top: Inches
    margin_right: Inches
    margin_bottom: Inches
    
    # Компоновка обычного слайда: "single_column", "two_columns_cards", "minimal_spacious"
    layout_style: str

# 1. «Академический»
# Светлый фон, тёмно-синие акценты, крупный заголовок, спокойная одноколоночная композиция.
ACADEMIC_THEME = PresentationTheme(
    id="academic",
    name="Академический",
    bg_color=RGBColor(248, 250, 252),        # #F8FAFC (Светлый чистый фон)
    title_color=RGBColor(15, 32, 66),         # #0F2042 (Глубокий тёмно-синий)
    subtitle_color=RGBColor(51, 65, 85),      # #334155 (Slate dark)
    text_color=RGBColor(30, 41, 59),          # #1E293B (Тёмный читаемый текст)
    accent_color=RGBColor(29, 78, 216),       # #1D4ED8 (Классический синий акцент)
    card_bg=None,
    card_border=None,
    font_title="Georgia",
    font_body="Calibri",
    title_slide_title_size=Pt(42),
    title_slide_sub_size=Pt(20),
    slide_title_size=Pt(32),
    body_text_size=Pt(18),
    margin_left=Inches(1.0),
    margin_top=Inches(0.8),
    margin_right=Inches(1.0),
    margin_bottom=Inches(0.8),
    layout_style="single_column"
)

# 2. «Технологичный»
# Тёмный фон, бирюзовые/неоновые акценты, карточки или две колонки.
TECH_THEME = PresentationTheme(
    id="tech",
    name="Технологичный",
    bg_color=RGBColor(15, 23, 42),            # #0F172A (Тёмный графитовый)
    title_color=RGBColor(241, 245, 249),      # #F1F5F9 (Светлый заголовок)
    subtitle_color=RGBColor(148, 163, 184),   # #94A3B8 (Серый подзаголовок)
    text_color=RGBColor(226, 232, 240),       # #E2E8F0 (Контрастный светлый текст)
    accent_color=RGBColor(6, 182, 212),       # #06B6D4 (Бирюзовый/циан)
    card_bg=RGBColor(30, 41, 59),             # #1E293B (Фон карточки)
    card_border=RGBColor(51, 65, 85),         # #334155 (Граница карточки)
    font_title="Segoe UI",
    font_body="Segoe UI",
    title_slide_title_size=Pt(44),
    title_slide_sub_size=Pt(20),
    slide_title_size=Pt(30),
    body_text_size=Pt(16),
    margin_left=Inches(0.8),
    margin_top=Inches(0.8),
    margin_right=Inches(0.8),
    margin_bottom=Inches(0.8),
    layout_style="two_columns_cards"
)

# 3. «Минималистичный»
# Нейтральный фон, один акцентный цвет, крупная типографика и свободное пространство.
MINIMAL_THEME = PresentationTheme(
    id="minimal",
    name="Минималистичный",
    bg_color=RGBColor(245, 245, 244),        # #F5F5F4 (Теплый нейтральный фон)
    title_color=RGBColor(28, 25, 23),         # #1C1917 (Глубокий почти черный)
    subtitle_color=RGBColor(120, 113, 108),   # #78716C (Спокойный серый)
    text_color=RGBColor(41, 37, 36),          # #292524 (Теплый темный)
    accent_color=RGBColor(225, 29, 72),       # #E11D48 (Один яркий розово-коралловый акцент)
    card_bg=None,
    card_border=None,
    font_title="Arial",
    font_body="Arial",
    title_slide_title_size=Pt(48),
    title_slide_sub_size=Pt(18),
    slide_title_size=Pt(36),
    body_text_size=Pt(17),
    margin_left=Inches(1.4),
    margin_top=Inches(1.0),
    margin_right=Inches(1.4),
    margin_bottom=Inches(1.0),
    layout_style="minimal_spacious"
)

THEMES: dict[str, PresentationTheme] = {
    "academic": ACADEMIC_THEME,
    "tech": TECH_THEME,
    "minimal": MINIMAL_THEME
}

def get_theme(style_id: str) -> PresentationTheme:
    """Возвращает тему по идентификатору или тему по умолчанию (academic)"""
    return THEMES.get(style_id, ACADEMIC_THEME)
