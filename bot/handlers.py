import os
import uuid
import logging
from pathlib import Path
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, FSInputFile
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext

from bot import config
from bot.states import PresentationFSM
from bot.keyboards import get_style_keyboard, get_cancel_keyboard, get_retry_keyboard
from bot.ai_service import generate_presentation_content, AIServiceError
from bot.pptx_generator import generate_presentation
from bot.pptx_generator.themes import get_theme

logger = logging.getLogger(__name__)
router = Router(name="presentation_router")

STYLE_NAMES = {
    "academic": "Академический",
    "tech": "Технологичный",
    "minimal": "Минималистичный"
}

@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    """Приветственное сообщение и запуск сценария"""
    await state.clear()
    welcome_text = (
        "👋 **Привет! Я бот для создания учебных презентаций.**\n\n"
        "Я помогу подготовить красивый доклад в формате PowerPoint (`.pptx`).\n\n"
        "💡 **Введите тему вашей презентации**, чтобы начать:"
    )
    await state.set_state(PresentationFSM.entering_topic)
    await message.answer(welcome_text, parse_mode="Markdown", reply_markup=get_cancel_keyboard())

@router.message(Command("new"))
async def cmd_new(message: Message, state: FSMContext):
    """Команда для начала новой презентации"""
    await state.clear()
    await state.set_state(PresentationFSM.entering_topic)
    await message.answer("📝 Введите тему для новой презентации:", reply_markup=get_cancel_keyboard())

@router.callback_query(F.data == "action:cancel")
async def process_cancel(callback: CallbackQuery, state: FSMContext):
    """Отмена текущего сценария"""
    await state.clear()
    await callback.answer("Создание презентации отменено")
    if callback.message:
        await callback.message.edit_text(
            "❌ Создание презентации отменено. Чтобы начать заново, введите команду /new или напишите тему."
        )

@router.callback_query(F.data == "action:back_to_topic")
async def process_back_to_topic(callback: CallbackQuery, state: FSMContext):
    """Возврат на шаг ввода темы до генерации"""
    await state.set_state(PresentationFSM.entering_topic)
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(
            "✏️ Введите новую тему презентации:",
            reply_markup=get_cancel_keyboard()
        )

@router.message(PresentationFSM.entering_topic)
async def process_topic_input(message: Message, state: FSMContext):
    """Обработка ввода темы и предложение выбора стиля"""
    topic = message.text.strip() if message.text else ""
    if len(topic) < 3:
        await message.answer("⚠️ Тема слишком короткая. Пожалуйста, напишите более развёрнутую тему:")
        return

    # Сохраняем тему в состоянии пользователя
    await state.update_data(
        topic=topic,
        slides_count=config.DEFAULT_SLIDES_COUNT,
        language=config.DEFAULT_LANGUAGE
    )
    await state.set_state(PresentationFSM.choosing_style)

    msg_text = (
        f"📌 **Тема:** {topic}\n\n"
        "🎨 **Выберите визуальный стиль оформления слайдов:**\n\n"
        "• **Академический** — светлый фон, тёмно-синие акценты, спокойная классическая композиция.\n"
        "• **Технологичный** — тёмный фон, неоновый циан, стильные карточки в две колонки.\n"
        "• **Минималистичный** — нейтральный фон, один яркий акцент, крупная типографика и воздух."
    )
    await message.answer(msg_text, parse_mode="Markdown", reply_markup=get_style_keyboard())

@router.callback_query(F.data.startswith("style:"), PresentationFSM.choosing_style)
async def process_style_choice(callback: CallbackQuery, state: FSMContext):
    """Выбор стиля и запуск генерации с защитой от повторных нажатий"""
    # Защита от гонки/повторного клика: проверяем текущее состояние
    current_state = await state.get_state()
    if current_state == PresentationFSM.generating.state:
        await callback.answer("⏳ Генерация уже выполняется. Пожалуйста, подождите...", show_alert=True)
        return

    # Переводим в состояние генерации
    await state.set_state(PresentationFSM.generating)
    await callback.answer()

    style_id = callback.data.split(":")[1]
    style_name = STYLE_NAMES.get(style_id, "Академический")
    
    # Сохраняем выбор стиля в состоянии
    await state.update_data(chosen_style=style_id, chosen_style_name=style_name)
    
    if callback.message:
        await callback.message.edit_text(
            f"🎨 Выбран стиль: **«{style_name}»**\n\n"
            f"⏳ **Создаю презентацию…** Составляю структуру слайдов и настраиваю оформление.",
            parse_mode="Markdown"
        )

    # Запуск процесса создания и отправки
    await execute_generation_and_send(callback.message, state)

@router.callback_query(F.data == "action:retry", PresentationFSM.failed)
async def process_retry(callback: CallbackQuery, state: FSMContext):
    """Повторная попытка генерации или отправки с сохранением темы и стиля"""
    current_state = await state.get_state()
    if current_state == PresentationFSM.generating.state:
        await callback.answer("⏳ Запрос уже обрабатывается...", show_alert=True)
        return

    await state.set_state(PresentationFSM.generating)
    await callback.answer()

    if callback.message:
        await callback.message.edit_text(
            "🔄 **Повторяю попытку создания презентации…** Пожалуйста, подождите.",
            parse_mode="Markdown"
        )

    await execute_generation_and_send(callback.message, state)

async def execute_generation_and_send(message: Message, state: FSMContext):
    """Основной пайплайн: AI-генерация структуры -> сборка PPTX -> отправка пользователю"""
    data = await state.get_data()
    topic = data.get("topic", "")
    style_id = data.get("chosen_style", "academic")
    style_name = data.get("chosen_style_name", STYLE_NAMES.get(style_id, "Академический"))
    slides_count = data.get("slides_count", config.DEFAULT_SLIDES_COUNT)
    language = data.get("language", config.DEFAULT_LANGUAGE)
    
    cached_file_path = data.get("generated_file_path")

    try:
        # Проверяем, есть ли уже сформированный файл на диске
        pptx_path: Path
        if cached_file_path and Path(cached_file_path).exists():
            logger.info(f"Используется уже сформированный файл из кэша: {cached_file_path}")
            pptx_path = Path(cached_file_path)
        else:
            # 1. Запрос к AI провайдеру (один вызов)
            content_data = await generate_presentation_content(
                topic=topic,
                slides_count=slides_count,
                language=language
            )

            # 2. Формирование уникального имени и сборка PPTX
            unique_id = uuid.uuid4().hex[:8]
            clean_topic = "".join(c for c in topic if c.isalnum() or c in (" ", "_", "-")).strip()[:30]
            filename = f"presentation_{clean_topic}_{style_id}_{unique_id}.pptx"
            pptx_path = config.OUTPUT_DIR / filename

            generate_presentation(
                data=content_data,
                style_id=style_id,
                output_path=pptx_path
            )

            # Сохраняем путь в состоянии
            await state.update_data(generated_file_path=str(pptx_path))

        # 3. Отправка файла пользователю
        document = FSInputFile(path=pptx_path, filename=pptx_path.name)
        caption = (
            f"✅ **Ваша презентация готова!**\n\n"
            f"📌 **Тема:** {topic}\n"
            f"🎨 **Стиль:** {style_name}\n\n"
            f"📥 Файл прикреплен ниже. Чтобы создать ещё одну, отправьте /new"
        )
        await message.answer_document(document=document, caption=caption, parse_mode="Markdown")

        # Успешное завершение: очищаем состояние
        await state.clear()

    except AIServiceError as e:
        logger.error(f"Ошибка AI сервиса при генерации презентации: {e}")
        await state.set_state(PresentationFSM.failed)
        error_msg = (
            f"❌ **Не удалось сгенерировать содержание презентации.**\n\n"
            f"Причина: {e}\n\n"
            "Вы можете повторить попытку с теми же параметрами или изменить тему."
        )
        await message.answer(error_msg, parse_mode="Markdown", reply_markup=get_retry_keyboard())

    except Exception as e:
        logger.error(f"Непредвиденная ошибка при создании/отправке файла: {e}", exc_info=True)
        await state.set_state(PresentationFSM.failed)
        error_msg = (
            "❌ **Произошла ошибка при формировании или отправке файла.**\n\n"
            "Пожалуйста, попробуйте повторить попытку."
        )
        await message.answer(error_msg, parse_mode="Markdown", reply_markup=get_retry_keyboard())
