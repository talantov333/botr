import asyncio
import logging
from datetime import datetime
from aiogram import Bot, Dispatcher, types, F
from aiogram.enums import ParseMode
from aiogram.filters import Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.client.default import DefaultBotProperties

# ========== НАСТРОЙКИ БОТА ==========
BOT_TOKEN = "8509046851:AAGk_pGZnHiTy2dRYdAkYWV-aa55NKhXk9s"

# АДМИНИСТРАТОР
ADMIN_ID = 8269473264  # Единственный администратор
ADMIN_USERNAME = "@Secret_Ro_o"  # Username администратора для отображения

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Инициализация бота
bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()

# Хранилище данных
pending_payments = {}  # {user_id: {данные о платеже}}
approved_users = set()  # Множество одобренных пользователей

# ========== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ==========
def is_admin(user_id: int) -> bool:
    """Проверяет, является ли пользователь администратором"""
    return user_id == ADMIN_ID

# ========== КЛАВИАТУРЫ ==========
def get_main_keyboard():
    """Основная клавиатура"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="💳 Оплатить доступ")],
            [KeyboardButton(text="❓ Помощь")],
            [KeyboardButton(text="📋 Мои платежи")]
        ],
        resize_keyboard=True,
        one_time_keyboard=False
    )

def get_admin_keyboard():
    """Клавиатура администратора"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📊 Статистика")],
            [KeyboardButton(text="📋 Все платежи")],
            [KeyboardButton(text="⚙️ Настройки")]
        ],
        resize_keyboard=True
    )

# ========== КОМАНДА /START ==========
@dp.message(Command("start"))
async def cmd_start(message: Message):
    user_id = message.from_user.id
    
    if is_admin(user_id):
        keyboard = get_admin_keyboard()
        welcome_text = (
            f"👑 <b>ПАНЕЛЬ АДМИНИСТРАТОРА</b>\n\n"
            f"ID администратора: <code>{ADMIN_ID}</code>\n"
            f"Username: {ADMIN_USERNAME}\n"
            f"Ожидают проверки: {len(pending_payments)}\n"
            f"Одобрено пользователей: {len(approved_users)}"
        )
    else:
        keyboard = get_main_keyboard()
        welcome_text = (
            "🔐 <b>ДОБРО ПОЖАЛОВАТЬ В БОТ ПЛАТНОГО ДОСТУПА!</b>\n\n"
            "Для получения доступа к закрытому каналу необходимо оплатить подписку.\n"
            "💵 <b>Стоимость: 1000 рублей</b>\n\n"
            "✅ После оплаты отправьте скриншот подтверждения\n"
            "⏱️ Администратор проверит платеж в течение 15 минут\n\n"
            "Нажмите <b>💳 Оплатить доступ</b> для получения реквизитов"
        )
    
    await message.answer(welcome_text, reply_markup=keyboard)

# ========== ОПЛАТА ==========
@dp.message(F.text == "💳 Оплатить доступ")
async def process_payment_request(message: Message):
    user_id = message.from_user.id
    
    # Проверяем, не оплатил ли уже
    if user_id in approved_users:
        await message.answer(
            "✅ <b>Вы уже оплатили доступ!</b>\n\n"
            "Ваш платеж был подтвержден администратором.\n"
            "Для получения доступа к каналу свяжитесь с администратором.",
            reply_markup=get_main_keyboard()
        )
        return
    
    payment_info = (
        "💳 <b>РЕКВИЗИТЫ ДЛЯ ОПЛАТЫ:</b>\n\n"
        "🏦 <b>Банк:</b> Сбербанк\n"
        "💳 <b>Карта:</b> <code>2202208127193333</code>\n"
        "📱 <b>Телефон:</b> <code>+79046581014</code>\n"
        "💵 <b>Сумма:</b> <b>1000 рублей</b>\n\n"
        "📋 <b>ИНСТРУКЦИЯ:</b>\n"
        "1️⃣ Переведите 1000 рублей на указанные реквизиты\n"
        "2️⃣ Сделайте четкий скриншот подтверждения оплаты\n"
        "3️⃣ Отправьте скриншот в этот чат\n\n"
        "✅ Администратор проверит ваш платеж в течение 15 минут\n\n"
        "<i>После подтверждения платежа администратор добавит вас в канал вручную</i>"
    )
    
    await message.answer(payment_info, reply_markup=types.ReplyKeyboardRemove())

@dp.message(F.text == "❓ Помощь")
async def process_help(message: Message):
    help_text = (
        "❓ <b>ЧАСТО ЗАДАВАЕМЫЕ ВОПРОСЫ:</b>\n\n"
        
        "💳 <b>Как оплатить?</b>\n"
        "1. Нажмите '💳 Оплатить доступ'\n"
        "2. Переведите 1000 рублей на карту/телефон\n"
        "3. Отправьте скриншот подтверждения\n\n"
        
        "✅ <b>Что после оплаты?</b>\n"
        "• Администратор проверит платеж (до 15 мин)\n"
        "• Вы получите уведомление о подтверждении\n"
        "• Администратор добавит вас в канал вручную\n\n"
        
        "⏰ <b>Не пришло подтверждение?</b>\n"
        "• Подождите до 20 минут\n"
        "• Проверьте правильность скриншота\n"
        "• Напишите в поддержку /support\n\n"
        
        "🔍 <b>Как узнать статус платежа?</b>\n"
        "• Нажмите '📋 Мои платежи'\n"
        "• Или напишите /status\n\n"
        
        "📞 <b>Техподдержка:</b>\n"
        f"Для связи с администратором: {ADMIN_USERNAME}"
    )
    
    await message.answer(help_text, reply_markup=get_main_keyboard())

@dp.message(F.text == "📋 Мои платежи")
@dp.message(Command("status"))
async def check_payment_status(message: Message):
    user_id = message.from_user.id
    
    if user_id in approved_users:
        await message.answer(
            "✅ <b>Ваш платеж подтвержден!</b>\n\n"
            "Администратор одобрил ваш платеж.\n"
            f"Для получения доступа к каналу свяжитесь с администратором {ADMIN_USERNAME}",
            reply_markup=get_main_keyboard()
        )
    elif user_id in pending_payments:
        payment_data = pending_payments[user_id]
        await message.answer(
            "⏳ <b>Ваш платеж проверяется</b>\n\n"
            f"Отправлен: {payment_data['time']}\n"
            "Статус: Ожидает проверки администратором\n\n"
            "Пожалуйста, подождите. Проверка занимает до 15 минут.",
            reply_markup=get_main_keyboard()
        )
    else:
        await message.answer(
            "❌ <b>У вас нет активных платежей</b>\n\n"
            "Сначала необходимо оплатить подписку.\n"
            "Нажмите '💳 Оплатить доступ' для оплаты.",
            reply_markup=get_main_keyboard()
        )

# ========== ОБРАБОТКА СКРИНШОТОВ ==========
@dp.message(F.photo)
async def process_screenshot(message: Message):
    user_id = message.from_user.id
    
    # Проверяем, не оплатил ли уже
    if user_id in approved_users:
        await message.answer(
            "✅ <b>Вы уже оплатили доступ!</b>\n\n"
            "Ваш платеж был подтвержден ранее.\n"
            f"Для получения доступа к каналу свяжитесь с администратором {ADMIN_USERNAME}",
            reply_markup=get_main_keyboard()
        )
        return
    
    # Проверяем, не отправил ли уже скриншот
    if user_id in pending_payments:
        await message.answer(
            "⏳ <b>Ваш скриншот уже проверяется</b>\n\n"
            "Пожалуйста, дождитесь ответа администратора.",
            reply_markup=get_main_keyboard()
        )
        return
    
    photo_id = message.photo[-1].file_id
    current_time = datetime.now()
    
    # Сохраняем информацию о платеже
    pending_payments[user_id] = {
        "photo_id": photo_id,
        "username": message.from_user.username or "Нет username",
        "full_name": message.from_user.full_name,
        "user_id": user_id,
        "time": current_time.strftime("%H:%M %d.%m.%Y")
    }
    
    # Уведомление пользователю
    await message.answer(
        "✅ <b>СКРИНШОТ ПОЛУЧЕН!</b>\n\n"
        "Администратор проверяет ваш платеж.\n"
        "⏱️ <i>Ожидайте ответа в течение 15 минут</i>\n\n"
        "После подтверждения вы получите уведомление.\n"
        "Администратор добавит вас в канал вручную.",
        reply_markup=get_main_keyboard()
    )
    
    # Отправка администратору для проверки
    admin_text = (
        f"🔄 <b>НОВЫЙ ПЛАТЕЖ НА ПРОВЕРКУ</b>\n\n"
        f"👤 <b>Пользователь:</b> {message.from_user.full_name}\n"
        f"📛 <b>Username:</b> @{message.from_user.username or 'нет'}\n"
        f"🆔 <b>ID:</b> <code>{user_id}</code>\n"
        f"🕐 <b>Время:</b> {current_time.strftime('%H:%M %d.%m.%Y')}\n"
        f"📷 <b>ID фото:</b> <code>{photo_id}</code>"
    )
    
    # Клавиатура для администратора
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="✅ ОДОБРИТЬ", 
                callback_data=f"approve_{user_id}"
            ),
            InlineKeyboardButton(
                text="❌ ОТКЛОНИТЬ", 
                callback_data=f"reject_{user_id}"
            )
        ],
        [
            InlineKeyboardButton(
                text="👤 Инфо о пользователе", 
                callback_data=f"info_{user_id}"
            )
        ]
    ])
    
    try:
        # Отправляем администратору
        await bot.send_photo(
            chat_id=ADMIN_ID,
            photo=photo_id,
            caption=admin_text,
            reply_markup=keyboard
        )
        
        logger.info(f"Скриншот от {user_id} отправлен администратору")
        
    except Exception as e:
        logger.error(f"Ошибка отправки администратору: {e}")
        if user_id in pending_payments:
            del pending_payments[user_id]
        await message.answer(
            "❌ Ошибка отправки данных. Попробуйте позже.",
            reply_markup=get_main_keyboard()
        )

# ========== ИНФОРМАЦИЯ О ПОЛЬЗОВАТЕЛЕ ==========
@dp.callback_query(F.data.startswith("info_"))
async def user_info_callback(callback: types.CallbackQuery):
    """Информация о пользователе для администратора"""
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Вы не администратор!", show_alert=True)
        return
    
    user_id = int(callback.data.split("_")[1])
    
    try:
        user = await bot.get_chat(user_id)
        
        info_text = (
            f"👤 <b>ИНФОРМАЦИЯ О ПОЛЬЗОВАТЕЛЕ</b>\n\n"
            f"<b>Имя:</b> {user.full_name}\n"
            f"<b>Username:</b> @{user.username or 'нет'}\n"
            f"<b>ID:</b> <code>{user.id}</code>\n"
            f"<b>Premium:</b> {'✅ Да' if user.is_premium else '❌ Нет'}\n"
            f"<b>Бот:</b> {'✅ Да' if user.is_bot else '❌ Нет'}\n"
            f"<b>Оплатил ранее:</b> {'✅ Да' if user_id in approved_users else '❌ Нет'}\n"
            f"<b>Ожидает проверки:</b> {'✅ Да' if user_id in pending_payments else '❌ Нет'}"
        )
        
        await callback.message.answer(info_text)
        await callback.answer("Информация отправлена")
        
    except Exception as e:
        await callback.answer(f"❌ Ошибка: {e}", show_alert=True)

# ========== ОДОБРЕНИЕ ОПЛАТЫ ==========
@dp.callback_query(F.data.startswith("approve_"))
async def approve_payment(callback: types.CallbackQuery):
    user_id = int(callback.data.split("_")[1])
    
    # Проверяем, является ли пользователь администратором
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Вы не администратор!", show_alert=True)
        return
    
    if user_id not in pending_payments:
        await callback.answer("❌ Платеж уже обработан", show_alert=True)
        return
    
    user_data = pending_payments[user_id]
    
    try:
        # Добавляем пользователя в список одобренных
        approved_users.add(user_id)
        
        # Уведомляем пользователя
        await bot.send_message(
            user_id,
            "🎉 <b>ОПЛАТА ПОДТВЕРЖДЕНА!</b>\n\n"
            f"✅ <b>Администратор {callback.from_user.full_name} одобрил ваш платеж!</b>\n\n"
            f"Теперь администратор добавит вас в канал вручную.\n"
            f"Для получения доступа свяжитесь с {ADMIN_USERNAME}\n\n"
            "Если в течение 30 минут вас не добавили в канал,\n"
            f"напишите администратору {ADMIN_USERNAME}",
            reply_markup=get_main_keyboard()
        )
        
        # Обновляем сообщение администратора
        await callback.message.edit_caption(
            caption=f"{callback.message.caption}\n\n"
                    f"✅ <b>ОДОБРЕНО</b>\n"
                    f"Администратор: {callback.from_user.full_name}\n"
                    f"Время: {datetime.now().strftime('%H:%M:%S')}\n"
                    f"📢 Пользователь уведомлен. Добавьте его в канал вручную.",
            reply_markup=None
        )
        
        logger.info(f"Пользователь {user_id} одобрен администратором")
        
    except Exception as e:
        error_msg = f"Ошибка обработки платежа {user_id}: {e}"
        logger.error(error_msg)
        await callback.message.answer(error_msg)
    
    # Удаляем из ожидающих
    if user_id in pending_payments:
        del pending_payments[user_id]
    
    await callback.answer()

# ========== ОТКЛОНЕНИЕ ОПЛАТЫ ==========
@dp.callback_query(F.data.startswith("reject_"))
async def reject_payment(callback: types.CallbackQuery):
    user_id = int(callback.data.split("_")[1])
    
    # Проверяем, является ли пользователь администратором
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Вы не администратор!", show_alert=True)
        return
    
    if user_id in pending_payments:
        user_data = pending_payments[user_id]
        
        reject_text = (
            "❌ <b>ОПЛАТА НЕ ПОДТВЕРЖДЕНА</b>\n\n"
            f"Администратор <b>{callback.from_user.full_name}</b> отклонил ваш платеж.\n\n"
            "<b>Возможные причины:</b>\n"
            "• Неверная сумма (должно быть 1000 рублей)\n"
            "• Нечитаемый скриншот\n"
            "• Реквизиты не совпадают\n"
            "• Отсутствие подтверждения оплаты\n\n"
            "<b>Что делать:</b>\n"
            "1. Проверьте правильность реквизитов\n"
            "2. Убедитесь, что сумма 1000 рублей\n"
            "3. Сделайте четкий скриншот чека/уведомления\n"
            "4. Отправьте скриншот повторно\n\n"
            "Для повторной оплаты нажмите '💳 Оплатить доступ'"
        )
        
        try:
            await bot.send_message(user_id, reject_text, reply_markup=get_main_keyboard())
        except:
            pass
        
        await callback.message.edit_caption(
            caption=f"{callback.message.caption}\n\n"
                    f"❌ <b>ОТКЛОНЕНО</b>\n"
                    f"Администратор: {callback.from_user.full_name}\n"
                    f"Время: {datetime.now().strftime('%H:%M:%S')}",
            reply_markup=None
        )
        
        del pending_payments[user_id]
        logger.info(f"Платеж от {user_id} отклонен администратором")
    
    await callback.answer()

# ========== КОМАНДЫ АДМИНИСТРАТОРА ==========
@dp.message(F.text == "📊 Статистика")
@dp.message(Command("admin"))
async def admin_stats(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("⛔ Доступ запрещен", reply_markup=get_main_keyboard())
        return
    
    stats_text = (
        f"👑 <b>ПАНЕЛЬ АДМИНИСТРАТОРА</b>\n\n"
        f"📊 <b>Статистика:</b>\n"
        f"• Ожидают проверки: <b>{len(pending_payments)}</b>\n"
        f"• Одобрено пользователей: <b>{len(approved_users)}</b>\n"
        f"• ID администратора: <code>{ADMIN_ID}</code>\n"
        f"• Username: {ADMIN_USERNAME}\n\n"
    )
    
    if pending_payments:
        stats_text += "<b>🔄 ОЖИДАЮТ ПРОВЕРКИ:</b>\n"
        for i, (uid, data) in enumerate(pending_payments.items(), 1):
            stats_text += f"{i}. ID: <code>{uid}</code> | {data['full_name']} | {data['time']}\n"
    
    if approved_users:
        stats_text += f"\n<b>✅ ОДОБРЕННЫЕ ПОЛЬЗОВАТЕЛИ ({len(approved_users)}):</b>\n"
        approved_list = list(approved_users)
        for i in range(min(10, len(approved_list))):
            stats_text += f"{i+1}. <code>{approved_list[i]}</code>\n"
        if len(approved_users) > 10:
            stats_text += f"... и еще {len(approved_users) - 10} пользователей\n"
    
    await message.answer(stats_text, reply_markup=get_admin_keyboard())

@dp.message(F.text == "📋 Все платежи")
async def admin_all_payments(message: Message):
    if not is_admin(message.from_user.id):
        return
    
    if not pending_payments and not approved_users:
        await message.answer("📭 Нет данных о платежах")
        return
    
    payments_text = "<b>📋 ВСЕ ПЛАТЕЖИ:</b>\n\n"
    
    if pending_payments:
        payments_text += "<b>⏳ ОЖИДАЮТ ПРОВЕРКИ:</b>\n"
        for i, (uid, data) in enumerate(pending_payments.items(), 1):
            payments_text += f"{i}. ID: <code>{uid}</code> | {data['full_name']} | {data['time']}\n"
        payments_text += "\n"
    
    if approved_users:
        payments_text += "<b>✅ ОДОБРЕННЫЕ:</b>\n"
        for i, uid in enumerate(list(approved_users)[:20], 1):
            payments_text += f"{i}. ID: <code>{uid}</code>\n"
        if len(approved_users) > 20:
            payments_text += f"... и еще {len(approved_users) - 20} пользователей\n"
    
    await message.answer(payments_text)

@dp.message(F.text == "⚙️ Настройки")
async def admin_settings(message: Message):
    if not is_admin(message.from_user.id):
        return
    
    settings_text = (
        f"⚙️ <b>НАСТРОЙКИ СИСТЕМЫ</b>\n\n"
        f"<b>Основные параметры:</b>\n"
        f"• ID администратора: <code>{ADMIN_ID}</code>\n"
        f"• Username: {ADMIN_USERNAME}\n"
        f"• Стоимость доступа: 1000 рублей\n\n"
        f"<b>Реквизиты оплаты:</b>\n"
        f"• Карта: 2202208127193333\n"
        f"• Телефон: +79046581014\n"
        f"• Банк: Сбербанк\n\n"
        f"<b>Функционал бота:</b>\n"
        f"• Прием скриншотов оплаты\n"
        f"• Проверка платежей администратором\n"
        f"• Уведомление пользователей\n"
        f"• Статистика платежей\n\n"
        f"<b>Команды:</b>\n"
        f"/admin - панель администратора\n"
        f"/status - статус платежа\n"
        f"/support - поддержка"
    )
    
    await message.answer(settings_text)

@dp.message(Command("clear_pending"))
async def clear_pending_command(message: Message):
    """Очистить ожидающие платежи"""
    if not is_admin(message.from_user.id):
        return
    
    count = len(pending_payments)
    pending_payments.clear()
    
    await message.answer(f"✅ Очищены ожидающие платежи. Удалено: {count} записей")

# ========== КОМАНДЫ ПОЛЬЗОВАТЕЛЕЙ ==========
@dp.message(Command("support"))
async def support_command(message: Message):
    """Поддержка"""
    support_text = (
        "📞 <b>ТЕХНИЧЕСКАЯ ПОДДЕРЖКА</b>\n\n"
        "Если у вас возникли проблемы:\n\n"
        "1. <b>Не приходит подтверждение оплаты</b>\n"
        "   • Подождите до 20 минут\n"
        "   • Проверьте правильность скриншота\n"
        "   • Напишите в этот чат\n\n"
        "2. <b>Не добавлен в канал после подтверждения</b>\n"
        "   • Подождите до 30 минут\n"
        "   • Администратор добавит вас в канал вручную\n"
        "   • Если прошло больше 30 минут, напишите снова\n\n"
        "3. <b>Другие вопросы</b>\n"
        "   • Опишите проблему в этом чате\n"
        "   • Администратор ответит в ближайшее время\n\n"
        f"<i>Свяжитесь с администратором: {ADMIN_USERNAME}</i>"
    )
    
    await message.answer(support_text, reply_markup=get_main_keyboard())

# ========== ЗАПУСК БОТА ==========
async def main():
    """Основная функция запуска бота"""
    logger.info("=" * 60)
    logger.info("🚀 ЗАПУСК БОТА")
    logger.info(f"🤖 Администратор: {ADMIN_ID}")
    logger.info(f"👤 Username администратора: {ADMIN_USERNAME}")
    logger.info("=" * 60)
    
    try:
        # Получаем информацию о боте
        bot_info = await bot.get_me()
        logger.info(f"Бот: @{bot_info.username}")
        
        # Отправляем приветственное сообщение администратору
        try:
            await bot.send_message(
                ADMIN_ID,
                "🤖 <b>Бот запущен!</b>\n\n"
                f"Ваш ID администратора: <code>{ADMIN_ID}</code>\n"
                f"Ваш username: {ADMIN_USERNAME}\n"
                f"Ссылка на бота: https://t.me/{bot_info.username}\n\n"
                "Функционал бота:\n"
                "• Прием скриншотов оплаты\n"
                "• Проверка платежей\n"
                "• Уведомление пользователей\n\n"
                "Используйте команду /admin для управления."
            )
        except Exception as e:
            logger.error(f"Не удалось отправить приветствие администратору: {e}")
        
        # Запускаем бота
        await bot.delete_webhook(drop_pending_updates=True)
        logger.info("✅ Бот запущен и готов к работе!")
        logger.info("=" * 60)
        
        await dp.start_polling(bot)
        
    except Exception as e:
        logger.error(f"❌ Фатальная ошибка: {e}")
    finally:
        await bot.session.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("👋 Бот остановлен")
    except Exception as e:
        logger.error(f"💥 Ошибка: {e}")