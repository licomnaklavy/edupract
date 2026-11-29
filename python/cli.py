import os
import json
import urllib.request
import urllib.error

SERVER_URL = "http://localhost:8080"

def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

def send_request(endpoint, data=None, method='POST'):
    url = f"{SERVER_URL}{endpoint}"
    req = urllib.request.Request(url, method=method)
    
    if data:
        req.add_header('Content-Type', 'application/json')
        req.data = json.dumps(data).encode('utf-8')
        
    try:
        with urllib.request.urlopen(req) as response:
            return json.loads(response.read().decode('utf-8'))
    except urllib.error.URLError:
        print("ОШИБКА: Сервер не запущен. Запустите server.py!")
        return None
    except Exception as e:
        print(f"Ошибка сети: {e}")
        return None

def main():
    while True:
        clear()
        print("=" * 50)
        print(" ХАБ ОБМЕНА (КЛИЕНТ) ")
        print("=" * 50)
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
            role = input("Роль (agronomist, supplier, buyer): ")
            res = send_request('/register', {'login': login, 'name': name, 'role': role})
            if res: print(f"Результат: {'Успешно' if res.get('success') else 'Ошибка'}")
            
        elif choice == "2":
            supplier = input("Логин поставщика: ")
            cid = input("ID культуры (1 или 2): ")
            weight = float(input("Вес (кг): "))
            date = input("Дата сбора (ГГГГ-ММ-ДД): ")
            res = send_request('/create_batch', {
                'supplier': supplier, 'culture_id': int(cid), 'volume': weight, 'date': date
            })
            if res and res.get('batch_id'):
                print(f"Партия создана! ID: {res['batch_id']}")
            else:
                print("Ошибка создания партии.")

        elif choice == "3":
            bid = int(input("ID партии: "))
            uploader = input("Логин загружающего: ")
            dtype = input("Тип (INVOICE, QUALITY_CERT, ACCEPTANCE_ACT): ")
            number = input("Номер документа: ")
            res = send_request('/attach_doc', {
                'batch_id': bid, 'uploader': uploader, 'type': dtype, 'number': number
            })
            if res: print(f"Документ загружен. ID: {res.get('doc_id')}")

        elif choice == "4":
            bid = int(input("ID партии: "))
            res = send_request('/validate', {'batch_id': bid})
            if res:
                print(f"Комплектность: {'ПОЛНАЯ' if res.get('complete') else 'НЕПОЛНАЯ'}")
                if not res.get('complete'):
                    print(f"Не хватает: {res.get('missing')}")

        elif choice == "5":
            bid = int(input("ID партии: "))
            buyer = input("Логин покупателя: ")
            res = send_request('/route', {'batch_id': bid, 'buyer': buyer})
            if res:
                print("Отправлено!" if res.get('success') else "Ошибка отправки.")

        elif choice == "6":
            res = send_request('/batches', method='GET')
            if res is not None:
                if not res: print("Партий нет.")
                for b in res:
                    print(f"[{b['id']}] {b['culture_name']} | {b['volume_kg']} кг | {b['status']}")
            
        elif choice == "0":
            break
            
        if choice != "0":
            input("\nНажмите Enter для продолжения...")

if __name__ == "__main__":
    main()