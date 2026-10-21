import os
import greenhouse_hub as hub

def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

def print_header():
    print("=" * 50)
    print(" ХАБ ОБМЕНА ИНФОРМАЦИЕЙ (ТЕПЛИЧНЫЙ КОМПЛЕКС) ")
    print("=" * 50)

def main():
    hub.init_storage()
    
    while True:
        clear()
        print_header()
        print("1. Зарегистрировать пользователя")
        print("2. Создать новую партию овощей")
        print("3. Загрузить документ к партии")
        print("4. Проверить комплектность партии")
        print("5. Отправить партию покупателю")
        print("6. Показать все партии и их статусы")
        print("0. Выход")
        print("-" * 50)
        
        choice = input("Выберите действие: ")
        
        if choice == "1":
            login = input("Логин: ")
            name = input("ФИО/Название: ")
            print("Роли: agronomist, operator, manager, supplier, buyer")
            role = input("Роль: ")
            res = hub.register_user(login, name, role)
            print(f"Результат: {'Успешно' if res else 'Ошибка (уже существует или неверная роль)'}")
            
        elif choice == "2":
            supplier = input("Логин поставщика: ")
            print("Доступные культуры: id=1 (Томат), id=2 (Огурец)")
            cid = input("ID культуры: ")
            weight = float(input("Вес (кг): "))
            date = input("Дата сбора (ГГГГ-ММ-ДД): ")
            res = hub.create_batch(supplier, int(cid), weight, date)
            if res:
                print(f"Партия успешно создана! ID: {res}")
            else:
                print("Ошибка: проверьте логин поставщика и ID культуры.")
            
        elif choice == "3":
            try:
                bid = int(input("ID партии: "))
                uploader = input("Логин загружающего: ")
                print("Типы: INVOICE, QUALITY_CERT, PHYTOSANITARY, ACCEPTANCE_ACT")
                dtype = input("Тип документа: ")
                number = input("Номер документа: ")
                res = hub.attach_document(bid, uploader, dtype, number)
                print(f"Результат: {'Успешно' if res else 'Ошибка (нет прав или партии)'}")
            except ValueError:
                print("Ошибка ввода ID.")

        elif choice == "4":
            try:
                bid = int(input("ID партии: "))
                val = hub.validate_batch_package(bid)
                if "error" in val:
                    print("Партия не найдена.")
                else:
                    print(f"Комплектность: {'ПОЛНАЯ' if val['complete'] else 'НЕПОЛНАЯ'}")
                    if not val['complete']:
                        print(f"Не хватает: {val['missing']}")
                    print(f"Текущий статус: {hub.batches[bid]['status']}")
            except ValueError:
                print("Ошибка ввода.")

        elif choice == "5":
            try:
                bid = int(input("ID партии: "))
                buyer = input("Логин покупателя: ")
                res = hub.route_to_buyer(bid, buyer)
                print(f"Результат: {'Отправлено' if res else 'Ошибка (партия не готова или неверный покупатель)'}")
            except ValueError:
                print("Ошибка ввода.")

        elif choice == "6":
            if not hub.batches:
                print("Партий нет.")
            for b in hub.batches.values():
                print(f"[{b['id']}] {b['culture_name']} | {b['volume_kg']} кг | Статус: {b['status']} | Покупатель: {b['buyer']}")
            
        elif choice == "0":
            break
        
        # Пауза (как в Java)
        if choice != "0":
            input("\nНажмите Enter для продолжения...")

if __name__ == "__main__":
    main()