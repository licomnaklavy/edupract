package ru.mirea.greenhouse;

import ru.mirea.greenhouse.model.*;
import ru.mirea.greenhouse.service.*;

import java.time.LocalDate;

public class Main {
    public static void main(String[] args) {
        HubService hub = new InMemoryHubService();

        // Пользователи
        hub.registerUser(new User("ivanov", "Иванов И.И.", Role.AGRONOMIST));
        hub.registerUser(new User("petrova", "Петрова П.П.", Role.OPERATOR));
        hub.registerUser(new User("teplica1", "Теплица №1", Role.SUPPLIER));
        hub.registerUser(new User("set_market", "Сеть «Маркет»", Role.BUYER));

        // Культуры
        hub.addCulture(new Culture(1, "Томат", 24.0, 65.0, 90));
        hub.addCulture(new Culture(2, "Огурец", 22.0, 70.0, 60));

        // Сообщения
        hub.publishMessage("ivanov", 1, "tomato-temp-2026",
                "Температура для томатов в норме.", 24.5, 66.0, null);

        // Партия
        int bid = hub.createBatch("teplica1", 1, 500.0, LocalDate.of(2026, 10, 15));
        System.out.println("Создана партия id=" + bid);

        // Агроном привязывает отчёт к партии
        hub.publishMessage("ivanov", 1, "batch1-agro-report",
                "Партия соответствует нормам.", 24.2, 65.5, bid);

        // Документы
        hub.attachDocument(bid, "teplica1", DocumentType.INVOICE, "INV-2026-001", "docs/inv001.pdf");
        hub.attachDocument(bid, "teplica1", DocumentType.QUALITY_CERT, "QC-2026-001", "docs/qc001.pdf");
        hub.attachDocument(bid, "teplica1", DocumentType.PHYTOSANITARY, "PHY-2026-001", "docs/phy001.pdf");
        hub.attachDocument(bid, "set_market", DocumentType.ACCEPTANCE_ACT, "ACT-2026-001", "docs/act001.pdf");

        // Комплектность
        ValidationResult val = hub.validateBatchPackage(bid);
        System.out.println("Комплектность: " + val);

        // Маршрутизация и приёмка
        hub.routeToBuyer(bid, "set_market");
        hub.acceptBatch(bid, "set_market", "ACT-2026-001");

        // Статистика
        System.out.println("Статусы партий: " + hub.countBatchesByStatus());
        System.out.println("Сообщения по авторам: " + hub.countByAuthor());
    }
}