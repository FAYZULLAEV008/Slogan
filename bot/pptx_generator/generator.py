import os
from pathlib import Path
from typing import Any, Dict, List
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.dml.color import RGBColor

from .themes import get_theme, PresentationTheme

# Размеры слайда 16:9
SLIDE_WIDTH = Inches(13.333)
SLIDE_HEIGHT = Inches(7.5)

def set_slide_background(slide, color: RGBColor):
    """Заливает фон слайда сплошным цветом темы"""
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = color

def create_title_slide(prs: Presentation, theme: PresentationTheme, title: str, subtitle: str):
    """Создает титульный слайд в соответствии с выбранным стилем"""
    blank_layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank_layout)
    set_slide_background(slide, theme.bg_color)
    
    # Расчет динамического размера заголовка в зависимости от длины
    title_size = theme.title_slide_title_size
    if len(title) > 60:
        title_size = Pt(max(28, title_size.pt - 10))
    elif len(title) > 40:
        title_size = Pt(max(32, title_size.pt - 6))

    if theme.id == "academic":
        # Академический стиль: строгая рамка/линия сверху, классический центрированный или левый блок
        # Верхняя акцентная полоса
        accent_bar = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            theme.margin_left, Inches(1.2),
            Inches(1.8), Inches(0.08)
        )
        accent_bar.fill.solid()
        accent_bar.fill.fore_color.rgb = theme.accent_color
        accent_bar.line.fill.background()

        # Текстовый фрейм
        tb = slide.shapes.add_textbox(
            theme.margin_left, Inches(1.5),
            SLIDE_WIDTH - (theme.margin_left * 2), Inches(4.5)
        )
        tf = tb.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.TOP

        p_title = tf.paragraphs[0]
        p_title.text = title
        p_title.font.name = theme.font_title
        p_title.font.size = title_size
        p_title.font.bold = True
        p_title.font.color.rgb = theme.title_color
        p_title.space_after = Pt(20)

        if subtitle:
            p_sub = tf.add_paragraph()
            p_sub.text = subtitle
            p_sub.font.name = theme.font_body
            p_sub.font.size = theme.title_slide_sub_size
            p_sub.font.color.rgb = theme.subtitle_color
            p_sub.space_after = Pt(30)

        p_footer = tf.add_paragraph()
        p_footer.text = "Учебная презентация • Доклад"
        p_footer.font.name = theme.font_body
        p_footer.font.size = Pt(14)
        p_footer.font.color.rgb = theme.subtitle_color

    elif theme.id == "tech":
        # Технологичный стиль: кибернетический акцент, плашка тега, неоновый циан
        # Бейдж-тег темы
        badge = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            theme.margin_left, Inches(1.2),
            Inches(2.4), Inches(0.4)
        )
        badge.fill.solid()
        badge.fill.fore_color.rgb = theme.card_bg
        badge.line.color.rgb = theme.accent_color
        badge.line.width = Pt(1.5)
        btf = badge.text_frame
        btf.vertical_anchor = MSO_ANCHOR.MIDDLE
        bp = btf.paragraphs[0]
        bp.text = "TECH REPORT 2026"
        bp.font.name = theme.font_body
        bp.font.size = Pt(11)
        bp.font.bold = True
        bp.font.color.rgb = theme.accent_color
        bp.alignment = PP_ALIGN.CENTER

        # Основной текст
        tb = slide.shapes.add_textbox(
            theme.margin_left, Inches(1.9),
            SLIDE_WIDTH - (theme.margin_left * 2), Inches(4.5)
        )
        tf = tb.text_frame
        tf.word_wrap = True

        p_title = tf.paragraphs[0]
        p_title.text = title
        p_title.font.name = theme.font_title
        p_title.font.size = title_size
        p_title.font.bold = True
        p_title.font.color.rgb = theme.title_color
        p_title.space_after = Pt(18)

        if subtitle:
            p_sub = tf.add_paragraph()
            p_sub.text = subtitle
            p_sub.font.name = theme.font_body
            p_sub.font.size = theme.title_slide_sub_size
            p_sub.font.color.rgb = theme.subtitle_color

        # Декоративная неоновая черта внизу
        bottom_bar = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            theme.margin_left, Inches(6.5),
            SLIDE_WIDTH - (theme.margin_left * 2), Inches(0.04)
        )
        bottom_bar.fill.solid()
        bottom_bar.fill.fore_color.rgb = theme.accent_color
        bottom_bar.line.fill.background()

    else:
        # Минималистичный: много «воздуха», акцентный маркер, крупная чистая типографика
        accent_dot = slide.shapes.add_shape(
            MSO_SHAPE.OVAL,
            theme.margin_left, Inches(1.8),
            Inches(0.3), Inches(0.3)
        )
        accent_dot.fill.solid()
        accent_dot.fill.fore_color.rgb = theme.accent_color
        accent_dot.line.fill.background()

        tb = slide.shapes.add_textbox(
            theme.margin_left + Inches(0.6), Inches(1.6),
            SLIDE_WIDTH - (theme.margin_left * 2) - Inches(0.6), Inches(4.8)
        )
        tf = tb.text_frame
        tf.word_wrap = True

        p_title = tf.paragraphs[0]
        p_title.text = title
        p_title.font.name = theme.font_title
        p_title.font.size = title_size
        p_title.font.bold = True
        p_title.font.color.rgb = theme.title_color
        p_title.space_after = Pt(24)

        if subtitle:
            p_sub = tf.add_paragraph()
            p_sub.text = subtitle
            p_sub.font.name = theme.font_body
            p_sub.font.size = theme.title_slide_sub_size
            p_sub.font.color.rgb = theme.subtitle_color

def create_content_slide(prs: Presentation, theme: PresentationTheme, slide_data: Dict[str, Any], slide_num: int, total_slides: int):
    """Создает информационный слайд с учетом стиля и переполнения контента"""
    blank_layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank_layout)
    set_slide_background(slide, theme.bg_color)
    
    title_text = slide_data.get("title", f"Слайд {slide_num}")
    bullets: List[str] = slide_data.get("bullets", [])

    # Расчет размера шрифта заголовка для предотвращения выхода за границы
    title_font_size = theme.slide_title_size
    if len(title_text) > 60:
        title_font_size = Pt(max(22, title_font_size.pt - 8))
    elif len(title_text) > 40:
        title_font_size = Pt(max(24, title_font_size.pt - 4))

    # Расчет размера шрифта и интервалов списка
    body_size = theme.body_text_size
    space_after = Pt(14)
    total_bullet_chars = sum(len(b) for b in bullets)
    if len(bullets) > 5 or total_bullet_chars > 350:
        body_size = Pt(max(13, body_size.pt - 3))
        space_after = Pt(8)
    elif len(bullets) > 4 or total_bullet_chars > 250:
        body_size = Pt(max(14, body_size.pt - 2))
        space_after = Pt(10)

    # 1. Заголовок слайда
    tb_header = slide.shapes.add_textbox(
        theme.margin_left, theme.margin_top,
        SLIDE_WIDTH - (theme.margin_left + theme.margin_right), Inches(1.1)
    )
    tf_h = tb_header.text_frame
    tf_h.word_wrap = True
    p_h = tf_h.paragraphs[0]
    p_h.text = title_text
    p_h.font.name = theme.font_title
    p_h.font.size = title_font_size
    p_h.font.bold = True
    p_h.font.color.rgb = theme.title_color

    # Разделитель под заголовком
    if theme.id == "academic":
        line = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            theme.margin_left, theme.margin_top + Inches(1.15),
            SLIDE_WIDTH - (theme.margin_left + theme.margin_right), Inches(0.02)
        )
        line.fill.solid()
        line.fill.fore_color.rgb = RGBColor(203, 213, 225)
        line.line.fill.background()
    elif theme.id == "tech":
        line = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            theme.margin_left, theme.margin_top + Inches(1.15),
            Inches(2.5), Inches(0.04)
        )
        line.fill.solid()
        line.fill.fore_color.rgb = theme.accent_color
        line.line.fill.background()

    # 2. Основное содержание (различная компоновка по стилям)
    content_top = theme.margin_top + Inches(1.35)
    content_height = SLIDE_HEIGHT - content_top - theme.margin_bottom

    if theme.id == "tech" and len(bullets) >= 2:
        # Технологичный стиль: две колонки с карточками
        col_width = (SLIDE_WIDTH - theme.margin_left - theme.margin_right - Inches(0.5)) / 2
        mid = (len(bullets) + 1) // 2
        col1_bullets = bullets[:mid]
        col2_bullets = bullets[mid:]

        for col_idx, col_items in enumerate([col1_bullets, col2_bullets]):
            left_pos = theme.margin_left + (col_idx * (col_width + Inches(0.5)))
            # Фоновая карточка
            card = slide.shapes.add_shape(
                MSO_SHAPE.ROUNDED_RECTANGLE,
                left_pos, content_top, col_width, content_height
            )
            card.fill.solid()
            card.fill.fore_color.rgb = theme.card_bg
            card.line.color.rgb = theme.card_border
            card.line.width = Pt(1.2)

            ctf = card.text_frame
            ctf.word_wrap = True
            ctf.margin_left = Inches(0.3)
            ctf.margin_right = Inches(0.3)
            ctf.margin_top = Inches(0.3)
            ctf.margin_bottom = Inches(0.3)

            for i, b_text in enumerate(col_items):
                p = ctf.paragraphs[0] if i == 0 else ctf.add_paragraph()
                p.text = f"• {b_text}"
                p.font.name = theme.font_body
                p.font.size = body_size
                p.font.color.rgb = theme.text_color
                p.space_after = space_after

    elif theme.id == "minimal":
        # Минималистичный: просторная колонка с аккуратными маркерами
        content_width = SLIDE_WIDTH - theme.margin_left - theme.margin_right
        tb = slide.shapes.add_textbox(theme.margin_left, content_top, content_width, content_height)
        tf = tb.text_frame
        tf.word_wrap = True

        for i, b_text in enumerate(bullets):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text = f"—  {b_text}"
            p.font.name = theme.font_body
            p.font.size = body_size
            p.font.color.rgb = theme.text_color
            p.space_after = space_after + Pt(4)

    else:
        # Академический: классическая одноколоночная академическая верстка
        content_width = SLIDE_WIDTH - theme.margin_left - theme.margin_right
        tb = slide.shapes.add_textbox(theme.margin_left, content_top, content_width, content_height)
        tf = tb.text_frame
        tf.word_wrap = True

        for i, b_text in enumerate(bullets):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text = f"•  {b_text}"
            p.font.name = theme.font_body
            p.font.size = body_size
            p.font.color.rgb = theme.text_color
            p.space_after = space_after

    # Номер слайда
    page_tb = slide.shapes.add_textbox(
        SLIDE_WIDTH - theme.margin_right - Inches(1.5),
        SLIDE_HEIGHT - Inches(0.6),
        Inches(1.5), Inches(0.4)
    )
    p_num = page_tb.text_frame.paragraphs[0]
    p_num.text = f"{slide_num} / {total_slides}"
    p_num.font.name = theme.font_body
    p_num.font.size = Pt(11)
    p_num.font.color.rgb = theme.subtitle_color
    p_num.alignment = PP_ALIGN.RIGHT

def generate_presentation(data: Dict[str, Any], style_id: str, output_path: Path) -> Path:
    """
    Генерирует PPTX файл на основе переданной структуры и выбранного стиля оформления.
    """
    theme = get_theme(style_id)
    prs = Presentation()
    prs.slide_width = SLIDE_WIDTH
    prs.slide_height = SLIDE_HEIGHT

    # 1. Титульный слайд
    title = data.get("title", "Презентация")
    subtitle = data.get("subtitle", "Учебный материал")
    create_title_slide(prs, theme, title, subtitle)

    # 2. Слайды с контентом
    slides: List[Dict[str, Any]] = data.get("slides", [])
    total_slides = len(slides) + 1

    for idx, slide_info in enumerate(slides, start=2):
        create_content_slide(prs, theme, slide_info, idx, total_slides)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(output_path))
    return output_path
