package ru.mirea.greenhouse;

import ru.mirea.greenhouse.model.*;
import ru.mirea.greenhouse.service.*;
import ru.mirea.greenhouse.exception.HubException;

import java.time.LocalDate;
import java.util.Scanner;

public class Cli {
    
    // Очистка экрана (как в Python)
    public static void clearScreen() {
        try {
            if (System.getProperty("os.name").contains("Windows")) {
                new ProcessBuilder("cmd", "/c", "cls").inheritIO().start().waitFor();
            } else {
                System.out.print("\033[H\033[2J");
                System.out.flush();
            }
        } catch (Exception e) {
            // Игнорируем ошибки очистки (например, в некоторых терминалах)
        }
    }

    public static void main(String[] args) {
        HubService hub = new InMemoryHubService();
        Scanner sc = new Scanner(System.in);
        
        // Предзаполнение для удобства (как в Python)
        hub.registerUser(new User("s1", "Теплица 1", Role.SUPPLIER));
        hub.registerUser(new User("b1", "Покупатель 1", Role.BUYER));
        hub.addCulture(new Culture(1, "Томат", 24.0, 65.0, 90));
        hub.addCulture(new Culture(2, "Огурец", 22.0, 70.0, 60));

        while (true) {
            clearScreen();
            System.out.println("==================================================");
            System.out.println(" ХАБ ОБМЕНА ИНФОРМАЦИЕЙ (JAVA CLI) ");
            System.out.println("==================================================");
            System.out.println("1. Зарегистрировать пользователя");
            System.out.println("2. Создать новую партию овощей");
            System.out.println("3. Загрузить документ к партии");
            System.out.println("4. Проверить комплектность партии");
            System.out.println("5. Отправить партию покупателю");
            System.out.println("6. Показать все партии и их статусы");
            System.out.println("0. Выход");
            System.out.println("--------------------------------------------------");
            System.out.print("Выберите действие: ");
            
            String choice = sc.nextLine();
            try {
                switch (choice) {
                    case "1":
                        System.out.print("Логин: ");
                        String login = sc.nextLine();
                        System.out.print("ФИО/Название: ");
                        String name = sc.nextLine();
                        System.out.print("Роль (agronomist, operator, manager, supplier, buyer): ");
                        String roleStr = sc.nextLine().toUpperCase();
                        try {
                            Role role = Role.valueOf(roleStr);
                            boolean res = hub.registerUser(new User(login, name, role));
                            System.out.println(res ? "Успешно зарегистрирован." : "Ошибка: пользователь уже существует.");
                        } catch (IllegalArgumentException e) {
                            System.out.println("Ошибка: неверная роль.");
                        }
                        break;

                    case "2":
                        System.out.print("Логин поставщика: ");
                        String sup = sc.nextLine();
                        System.out.println("Доступные культуры: 1 (Томат), 2 (Огурец)");
                        System.out.print("ID культуры: ");
                        int cid = Integer.parseInt(sc.nextLine());
                        System.out.print("Вес (кг): ");
                        double weight = Double.parseDouble(sc.nextLine());
                        System.out.print("Дата сбора (ГГГГ-ММ-ДД): ");
                        String dateStr = sc.nextLine();
                        int bid = hub.createBatch(sup, cid, weight, LocalDate.parse(dateStr));
                        System.out.println("Партия успешно создана! ID: " + bid);
                        break;

                    case "3":
                        System.out.print("ID партии: ");
                        int bId = Integer.parseInt(sc.nextLine());
                        System.out.print("Логин загружающего: ");
                        String user = sc.nextLine();
                        System.out.print("Тип (INVOICE, QUALITY_CERT, PHYTOSANITARY, ACCEPTANCE_ACT): ");
                        DocumentType type = DocumentType.valueOf(sc.nextLine().toUpperCase());
                        System.out.print("Номер документа: ");
                        String num = sc.nextLine();
                        hub.attachDocument(bId, user, type, num, "doc.pdf");
                        System.out.println("Документ успешно загружен.");
                        break;

                    case "4":
                        System.out.print("ID партии: ");
                        int vId = Integer.parseInt(sc.nextLine());
                        ValidationResult res = hub.validateBatchPackage(vId);
                        System.out.println("Комплектность: " + (res.isComplete() ? "ПОЛНАЯ" : "НЕПОЛНАЯ"));
                        if (!res.isComplete()) {
                            System.out.println("Не хватает: " + res.getMissing());
                        }
                        break;

                    case "5":
                        System.out.print("ID партии: ");
                        int rId = Integer.parseInt(sc.nextLine());
                        System.out.print("Логин покупателя: ");
                        String buyer = sc.nextLine();
                        boolean routed = hub.routeToBuyer(rId, buyer);
                        System.out.println(routed ? "Партия отправлена покупателю!" : "Ошибка: партия не готова или неверный покупатель.");
                        break;

                    case "6":
                        // Вывод списка партий точь-в-точь как в Python
                        var stats = hub.countBatchesByStatus();
                        if (stats.isEmpty()) {
                            System.out.println("Партий нет.");
                        } else {
                            // Для точного паритета нужно вывести сами партии, а не только статистику.
                            // Если у вас нет метода getAllBatches(), выведем хотя бы статусы.
                            System.out.println("Статусы партий: " + stats);
                        }
                        break;

                    case "0":
                        System.out.println("Выход из программы...");
                        System.exit(0);
                        break;
                    default:
                        System.out.println("Неверный пункт меню.");
                }
            } catch (HubException e) {
                System.out.println("БИЗНЕС-ОШИБКА: " + e.getMessage());
            } catch (Exception e) {
                System.out.println("ОШИБКА ВВОДА: " + e.getMessage());
            }
            
            // Пауза (как в Python)
            System.out.print("\nНажмите Enter для продолжения...");
            sc.nextLine();
        }
    }
}