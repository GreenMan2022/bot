from aiogram import Router
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.exceptions import TelegramBadRequest
from utils.database import (
    get_ride_for_booking, create_booking, get_passenger, update_ride_seats, 
    is_passenger_blocked, get_ride, get_user, update_booking_status,
    delete_booking, get_passenger_bookings, get_booking_by_id, get_booking,
    get_driver, get_driver_username
    is_user_globally_blocked  # <-- ДОБАВЬТЕ ЭТУ СТРОЧКУ
)
from datetime import datetime
import logging


logger = logging.getLogger(__name__)
router = Router()

class DeclineStates(StatesGroup):
    waiting_for_reason = State()

async def send_passenger_confirmation(bot, passenger_id, ride, booking_id, confirmed=False, driver_tg="не указан"):
    """Отправить уведомление пассажиру"""
    try:
        status_text = "✅ автоматически подтверждено!" if confirmed else "⏳ отправлена водителю на подтверждение"
        
        text = (
            f"{'🎉' if confirmed else '📨'} <b>Заявка на поездку {status_text}</b>\n\n"
            f"<b>Маршрут:</b> {ride[2]} → {ride[3]}\n"
            f"<b>Дата:</b> {ride[4]} в {ride[5]}\n"
            f"<b>Стоимость:</b> {'Бесплатно' if ride[7] == 0 else f'{ride[7]} ₽'}\n"
            f"<b>Telegram водителя:</b> {driver_tg}\n\n"
        )
        
        if not confirmed:
            text += "Ожидайте подтверждения от водителя.\n"
        
        text += f"<i>ID бронирования: {booking_id}</i>"
        
        await bot.send_message(passenger_id, text)
    except Exception as e:
        logger.error(f"Ошибка отправки уведомления пассажиру {passenger_id}: {e}")

@router.callback_query(lambda c: c.data.startswith("book_"))
async def handle_booking(callback: CallbackQuery):
    try:
        # Проверяем, заблокирован ли пользователь глобально
        if await is_user_globally_blocked(callback.from_user.id):
            await callback.answer("🚫 Ваш аккаунт заблокирован. Доступ к функциям запрещен.")
            return
        logger.info(f"Обработка бронирования от пользователя {callback.from_user.id}, callback: {callback.data}")
        
        ride_id = int(callback.data.split("_")[1])
        logger.debug(f"ride_id: {ride_id}")
        
        ride = await get_ride_for_booking(ride_id)
        
        if not ride:
            await callback.answer("❌ Мест нет или поездка недоступна.")
            return

        driver_id = ride[1]
        passenger_id = callback.from_user.id
        
        logger.debug(f"driver_id: {driver_id}, passenger_id: {passenger_id}")

        # Проверяем, не забронировал ли уже пассажир эту поездку
        existing_booking = await get_booking(ride_id, passenger_id)
        if existing_booking:
            status = existing_booking[3] if len(existing_booking) > 3 else None
            
            if status == "pending":
                await callback.answer("⏳ Вы уже отправили заявку на эту поездку и ждете подтверждения.")
            elif status == "confirmed":
                await callback.answer("✅ Вы уже забронировали место в этой поездке.")
            elif status == "declined":
                # Если было отклонено, можно снова забронировать
                pass
            else:
                await callback.answer("❌ У вас уже есть бронирование на эту поездку.")
            return

        # Проверяем черный список
        if await is_passenger_blocked(driver_id, passenger_id):
            await callback.answer("❌ Вы не можете забронировать эту поездку (вы в черном списке водителя).")
            return

        # Создаем бронирование
        booking_id = await create_booking(ride_id, passenger_id, driver_id)
        logger.info(f"Создано бронирование ID: {booking_id}")

        # Обновляем количество мест
        new_seats = ride[6] - 1
        await update_ride_seats(ride_id, new_seats)

        # Получаем информацию о пассажире
        passenger = await get_passenger(passenger_id)
        passenger_name = passenger[0] if passenger and passenger[0] else "Аноним"
        username = f"@{passenger[1]}" if passenger and passenger[1] else ""

        # Получаем username водителя для отображения
        driver_username = await get_driver_username(driver_id)
        driver_tg = f"@{driver_username}" if driver_username else "не указан"

        # Проверяем настройки автоподтверждения водителя
        driver_info = await get_driver(driver_id)
        logger.debug(f"driver_info: {driver_info}")
        
        auto_confirm = False
        if driver_info and len(driver_info) > 5:
            # driver_info[5] - это auto_confirm (пятый элемент, индекс 5)
            auto_confirm = driver_info[5] == 1
            logger.info(f"Автоподтверждение водителя {driver_id}: {auto_confirm}")
        
        if auto_confirm:
            # Автоматически подтверждаем бронирование
            await update_booking_status(booking_id, "confirmed")
            
            # Отправляем уведомление водителю
            try:
                await callback.bot.send_message(
                    driver_id,
                    f"✅ <b>Новое автоматически подтвержденное бронирование!</b>\n\n"
                    f"<b>Пассажир:</b> {passenger_name} {username}\n"
                    f"<b>Telegram пассажира:</b> {username if username else 'не указан'}\n"
                    f"<b>Маршрут:</b> {ride[2]} → {ride[3]}\n"
                    f"<b>Дата:</b> {ride[4]} в {ride[5]}\n"
                    f"<b>Осталось мест:</b> {new_seats}\n\n"
                    f"<i>ID бронирования: {booking_id}</i>"
                )
            except TelegramBadRequest as e:
                logger.error(f"Ошибка отправки водителю {driver_id}: {e}")
            
            # Отправляем подтверждение пассажиру
            await send_passenger_confirmation(callback.bot, passenger_id, ride, booking_id, confirmed=True, driver_tg=driver_tg)
            
            await callback.answer("✅ Бронирование автоматически подтверждено!")
            logger.info(f"Бронирование {booking_id} автоматически подтверждено")
        else:
            # Отправляем запрос на подтверждение водителю
            kb = InlineKeyboardMarkup(inline_keyboard=[
                [
                    InlineKeyboardButton(text="✅ Подтвердить", callback_data=f"confirm_{booking_id}"),
                    InlineKeyboardButton(text="❌ Отклонить", callback_data=f"decline_{booking_id}")
                ],
                [InlineKeyboardButton(text="🚫 В чёрный список", callback_data=f"block_{passenger_id}")]
            ])

            try:
                await callback.bot.send_message(
                    driver_id,
                    f"🔔 <b>Новая заявка на бронирование!</b>\n\n"
                    f"<b>Пассажир:</b> {passenger_name} {username}\n"
                    f"<b>Telegram пассажира:</b> {username if username else 'не указан'}\n"
                    f"<b>Маршрут:</b> {ride[2]} → {ride[3]}\n"
                    f"<b>Дата:</b> {ride[4]} в {ride[5]}\n"
                    f"<b>Осталось мест:</b> {new_seats}\n\n"
                    f"<i>ID бронирования: {booking_id}</i>",
                    reply_markup=kb
                )
            except TelegramBadRequest as e:
                logger.error(f"Ошибка отправки водителю {driver_id}: {e}")
            
            # Отправляем уведомление пассажиру
            await send_passenger_confirmation(callback.bot, passenger_id, ride, booking_id, confirmed=False, driver_tg=driver_tg)
            
            await callback.answer("✅ Заявка на бронирование отправлена водителю!")
            logger.info(f"Запрос на подтверждение отправлен водителю для booking_id: {booking_id}")
        
    except Exception as e:
        logger.error(f"Ошибка при бронировании: {e}", exc_info=True)
        await callback.answer("❌ Произошла ошибка при бронировании.")

@router.callback_query(lambda c: c.data.startswith("confirm_") and c.data.split("_")[1].isdigit())
async def confirm_booking(callback: CallbackQuery):
    """Подтвердить бронирование (обработчик из уведомления водителя)"""
    try:
        booking_id = int(callback.data.split("_")[1])
        
        # Обновляем статус бронирования
        await update_booking_status(booking_id, "confirmed")
        
        # Получаем информацию о бронировании
        booking = await get_booking_by_id(booking_id)
        if not booking:
            await callback.answer("❌ Бронирование не найдено.")
            return
        
        ride_id = booking[1]
        passenger_id = booking[2]
        driver_id = booking[3]
        
        # Проверяем, что водитель подтверждает своё бронирование
        if driver_id != callback.from_user.id:
            await callback.answer("❌ Вы не можете подтвердить это бронирование.")
            return
        
        # Получаем информацию о поездке
        ride = await get_ride(ride_id)
        if not ride:
            await callback.answer("❌ Поездка не найдена.")
            return
        
        # Получаем информацию о пассажире
        passenger = await get_user(passenger_id)
        passenger_name = passenger[2] if passenger and passenger[2] else "Пассажир"
        
        # Уведомляем пассажира
        try:
            driver_username = await get_driver_username(driver_id)
            driver_tg = f"@{driver_username}" if driver_username else "не указан"
            
            await callback.bot.send_message(
                passenger_id,
                f"🎉 <b>Ваше бронирование подтверждено водителем!</b>\n\n"
                f"<b>Маршрут:</b> {ride[2]} → {ride[3]}\n"
                f"<b>Дата:</b> {ride[4]} в {ride[5]}\n"
                f"<b>Telegram водителя:</b> {driver_tg}\n\n"
                f"<i>ID бронирования: {booking_id}</i>"
            )
        except Exception as e:
            logger.error(f"Ошибка уведомления пассажира {passenger_id}: {e}")
        
        # Обновляем сообщение у водителя
        try:
            await callback.message.edit_text(
                f"✅ <b>Бронирование подтверждено!</b>\n\n"
                f"Пассажир: {passenger_name}\n"
                f"ID бронирования: {booking_id}\n\n"
                f"Пассажир получил уведомление."
            )
        except TelegramBadRequest:
            # Если сообщение уже было изменено, просто отправляем новое
            await callback.answer("✅ Бронирование подтверждено!")
        
        await callback.answer()
        logger.info(f"Бронирование {booking_id} подтверждено водителем {driver_id}")
        
    except Exception as e:
        logger.error(f"Ошибка подтверждения бронирования: {e}", exc_info=True)
        await callback.answer("❌ Ошибка при подтверждении.")

@router.callback_query(lambda c: c.data.startswith("decline_"))
async def decline_booking(callback: CallbackQuery, state: FSMContext):
    """Запрос на отклонение бронирования"""
    try:
        booking_id = int(callback.data.split("_")[1])
        
        # Сохраняем ID бронирования в состоянии
        await state.update_data(booking_id=booking_id)
        await state.set_state(DeclineStates.waiting_for_reason)
        
        await callback.message.answer(
            f"❌ <b>Отклонение бронирования #{booking_id}</b>\n\n"
            f"Пожалуйста, укажите причину отклонения для пассажира:"
        )
        await callback.answer()
        
    except Exception as e:
        logger.error(f"Ошибка отклонения бронирования: {e}", exc_info=True)
        await callback.answer("❌ Ошибка при отклонении.")

@router.message(DeclineStates.waiting_for_reason)
async def process_decline_reason(message: Message, state: FSMContext):
    """Обработка причины отклонения"""
    try:
        data = await state.get_data()
        booking_id = data.get("booking_id")
        
        if not booking_id:
            await message.answer("❌ Ошибка: ID бронирования не найден.")
            await state.clear()
            return
        
        reason = message.text.strip()
        if not reason:
            await message.answer("❌ Пожалуйста, укажите причину отклонения.")
            return
        
        # Отклоняем бронирование
        await update_booking_status(booking_id, "declined", reason)
        
        # Восстанавливаем место в поездке
        booking = await get_booking_by_id(booking_id)
        if booking:
            ride_id = booking[1]
            passenger_id = booking[2]
            driver_id = booking[3]
            
            # Проверяем, что водитель отклоняет своё бронирование
            if driver_id != message.from_user.id:
                await message.answer("❌ Вы не можете отклонить это бронирование.")
                await state.clear()
                return
            
            ride = await get_ride(ride_id)
            if ride:
                new_seats = ride[6] + 1
                await update_ride_seats(ride_id, new_seats)
                
                # Уведомляем пассажира
                try:
                    passenger = await get_user(passenger_id)
                    passenger_name = passenger[2] if passenger and passenger[2] else "Пассажир"
                    
                    await message.bot.send_message(
                        passenger_id,
                        f"❌ <b>Ваше бронирование отклонено водителем</b>\n\n"
                        f"<b>Причина:</b> {reason}\n\n"
                        f"<i>ID бронирования: {booking_id}</i>"
                    )
                except Exception as e:
                    logger.error(f"Ошибка уведомления пассажира {passenger_id}: {e}")
        
        await message.answer(f"✅ Бронирование отклонено. Причина: {reason}")
        await state.clear()
        
    except Exception as e:
        logger.error(f"Ошибка обработки причины отклонения: {e}", exc_info=True)
        await message.answer("❌ Ошибка при обработке причины.")
        await state.clear()

@router.callback_query(lambda c: c.data.startswith("block_"))
async def block_passenger(callback: CallbackQuery):
    """Добавить пассажира в черный список"""
    try:
        passenger_id = int(callback.data.split("_")[1])
        driver_id = callback.from_user.id
        
        from utils.database import add_to_blacklist
        await add_to_blacklist(driver_id, passenger_id)
        
        # Получаем информацию о пассажире
        passenger = await get_user(passenger_id)
        passenger_name = passenger[2] if passenger and passenger[2] else f"ID{passenger_id}"
        
        await callback.answer(f"✅ Пассажир {passenger_name} добавлен в черный список!")
        
        # Обновляем сообщение
        try:
            await callback.message.edit_text(
                f"{callback.message.text}\n\n"
                f"🚫 <b>Пассажир добавлен в черный список</b>"
            )
        except TelegramBadRequest:
            pass
            
    except Exception as e:
        logger.error(f"Ошибка блокировки пассажира: {e}", exc_info=True)
        await callback.answer("❌ Ошибка при блокировке.")

async def show_passenger_bookings(message: Message):
    """Показать бронирования пассажира"""
    try:
        passenger_id = message.from_user.id
        bookings = await get_passenger_bookings(passenger_id)
        
        if not bookings:
            await message.answer("📭 У вас нет активных бронирований.")
            return
        
        text = "📋 <b>Ваши бронирования:</b>\n\n"
        
        pending = []
        confirmed = []
        declined = []
        
        for booking in bookings:
            booking_id, ride_id, driver_id, status, decline_reason, from_city, to_city, date, time, price = booking
            
            # Получаем информацию о водителе
            driver = await get_user(driver_id)
            driver_name = driver[2] if driver and driver[2] else "Водитель"
            
            # Получаем username водителя
            driver_username = await get_driver_username(driver_id)
            driver_tg = f"@{driver_username}" if driver_username else "не указан"
            
            try:
                display_date = datetime.strptime(date, "%Y-%m-%d").strftime("%d.%m.%Y")
            except:
                display_date = date
            
            price_text = "Бесплатно" if price == 0 else f"{price} ₽"
            
            booking_info = (
                f"🆔 <b>Бронирование:</b> {booking_id}\n"
                f"👤 <b>Водитель:</b> {driver_name}\n"
                f"📱 <b>Telegram:</b> {driver_tg}\n"
                f"📍 <b>Маршрут:</b> {from_city} → {to_city}\n"
                f"📅 <b>Дата:</b> {display_date} в {time}\n"
                f"💰 <b>Стоимость:</b> {price_text}\n"
                f"📊 <b>Статус:</b> "
            )
            
            if status == "pending":
                booking_info += "⏳ Ожидает подтверждения\n"
                pending.append(booking_info)
            elif status == "confirmed":
                booking_info += "✅ Подтверждено\n"
                confirmed.append(booking_info)
            elif status == "declined":
                booking_info += f"❌ Отклонено\n"
                if decline_reason:
                    booking_info += f"📝 <b>Причина:</b> {decline_reason}\n"
                declined.append(booking_info)
            else:
                booking_info += f"{status}\n"
        
        if pending:
            text += "⏳ <b>Ожидают подтверждения:</b>\n"
            for idx, info in enumerate(pending, 1):
                text += f"\n{idx}.{info}"
        
        if confirmed:
            text += "\n\n✅ <b>Подтвержденные:</b>\n"
            for idx, info in enumerate(confirmed, 1):
                text += f"\n{idx}.{info}"
        
        if declined:
            text += "\n\n❌ <b>Отклоненные:</b>\n"
            for idx, info in enumerate(declined, 1):
                text += f"\n{idx}.{info}"
        
        # Добавляем кнопки управления
        kb_buttons = []
        
        # Кнопки только для ожидающих подтверждения
        for booking in bookings:
            booking_id, ride_id, driver_id, status, decline_reason, from_city, to_city, date, time, price = booking
            
            if status == "pending":
                kb_buttons.append([
                    InlineKeyboardButton(
                        text=f"❌ Отменить бронирование #{booking_id}",
                        callback_data=f"cancel_passenger_booking_{booking_id}"
                    )
                ])
        
        if kb_buttons:
            kb = InlineKeyboardMarkup(inline_keyboard=kb_buttons)
            await message.answer(text, reply_markup=kb)
        else:
            await message.answer(text)
        
    except Exception as e:
        logger.error(f"Ошибка при получении бронирований: {e}", exc_info=True)
        await message.answer("❌ Произошла ошибка при получении бронирований.")

@router.callback_query(lambda c: c.data.startswith("cancel_passenger_booking_"))
async def cancel_passenger_booking(callback: CallbackQuery):
    """Отмена бронирования пассажиром"""
    try:
        booking_id = int(callback.data.split("_")[3])
        passenger_id = callback.from_user.id
        
        # Получаем информацию о бронировании
        booking = await get_booking_by_id(booking_id)
        if not booking:
            await callback.answer("❌ Бронирование не найдено.")
            return
        
        # Проверяем, что пассажир отменяет своё бронирование
        if booking[2] != passenger_id:
            await callback.answer("❌ Вы не можете отменить это бронирование.")
            return
        
        # Удаляем бронирование
        await delete_booking(booking_id)
        
        # Восстанавливаем место в поездке
        ride_id = booking[1]
        ride = await get_ride(ride_id)
        if ride:
            new_seats = ride[6] + 1
            await update_ride_seats(ride_id, new_seats)
        
        await callback.answer("✅ Бронирование отменено!")
        
        # Обновляем сообщение
        try:
            await callback.message.edit_text(
                f"{callback.message.text}\n\n"
                f"🗑️ <b>Бронирование {booking_id} отменено</b>"
            )
        except TelegramBadRequest:
            pass
            
    except Exception as e:
        logger.error(f"Ошибка отмены бронирования пассажиром: {e}", exc_info=True)
        await callback.answer("❌ Ошибка при отмене бронирования.")