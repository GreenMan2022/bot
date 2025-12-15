import asyncio
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

async def test_booking_system():
    from utils.database import init_db, save_user, add_ride, get_user, get_driver
    
    print("Тестирование системы бронирования...")
    
    await init_db()
    
    # Создаем тестового водителя с автоподтверждением ВЫКЛЮЧЕНО
    await save_user(
        user_id=111111,
        role="driver",
        first_name="ТестВодитель",
        username="testdriver",
        car_brand="Toyota",
        car_color="Красный",
        car_number="А111АА777",
        auto_confirm=False
    )
    
    # Создаем тестового водителя с автоподтверждением ВКЛЮЧЕНО
    await save_user(
        user_id=222222,
        role="driver",
        first_name="ТестВодительАвто",
        username="testdriverauto",
        car_brand="Honda",
        car_color="Синий",
        car_number="В222ВВ777",
        auto_confirm=True
    )
    
    # Создаем тестового пассажира
    await save_user(
        user_id=333333,
        role="passenger",
        first_name="ТестПассажир",
        username="testpassenger"
    )
    
    # Проверяем данные
    driver1 = await get_user(111111)
    driver2 = await get_user(222222)
    passenger = await get_user(333333)
    
    print(f"\nВодитель 1 (автоподтверждение ВЫКЛЮЧЕНО):")
    print(f"  Имя: {driver1[2]}")
    print(f"  Автоподтверждение: {driver1[7]}")
    
    print(f"\nВодитель 2 (автоподтверждение ВКЛЮЧЕНО):")
    print(f"  Имя: {driver2[2]}")
    print(f"  Автоподтверждение: {driver2[7]}")
    
    print(f"\nПассажир:")
    print(f"  Имя: {passenger[2]}")
    
    # Проверяем функцию get_driver
    driver_info1 = await get_driver(111111)
    driver_info2 = await get_driver(222222)
    
    print(f"\nФункция get_driver для водителя 1:")
    print(f"  Данные: {driver_info1}")
    print(f"  Автоподтверждение (элемент 5): {driver_info1[5] if driver_info1 else 'нет данных'}")
    
    print(f"\nФункция get_driver для водителя 2:")
    print(f"  Данные: {driver_info2}")
    print(f"  Автоподтверждение (элемент 5): {driver_info2[5] if driver_info2 else 'нет данных'}")
    
    print("\n✅ Тест завершен!")

if __name__ == "__main__":
    asyncio.run(test_booking_system())
    input("\nНажмите Enter для выхода...")