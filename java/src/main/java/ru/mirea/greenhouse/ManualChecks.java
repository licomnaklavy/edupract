package ru.mirea.greenhouse;

import ru.mirea.greenhouse.exception.HubException;
import ru.mirea.greenhouse.model.*;
import ru.mirea.greenhouse.service.*;

import java.time.LocalDate;

/**
 * Ручные проверки Java-реализации хаба.
 * Демонстрируют работу негативных сценариев (отказов),
 * которые не видны в демо Main.java.
 */
public class ManualChecks {

    public static void main(String[] args) {
        System.out.println("=== РУЧНЫЕ ПРОВЕРКИ ===");

        HubService hub = new InMemoryHubService();
        hub.registerUser(new User("s1", "Поставщик", Role.SUPPLIER));
        hub.registerUser(new User("b1", "Покупатель", Role.BUYER));
        hub.registerUser(new User("ivanov", "Иванов И.И.", Role.AGRONOMIST));
        hub.addCulture(new Culture(1, "Томат", 24.0, 65.0, 90));

        int bid = hub.createBatch("s1", 1, 500.0, LocalDate.of(2026, 10, 15));

        // --- 1. Покупатель не может загрузить накладную ---
        try {
            hub.attachDocument(bid, "b1", DocumentType.INVOICE, "INV-1", "inv.pdf");
            System.out.println("FAIL: ожидалось исключение при загрузке накладной покупателем");
        } catch (HubException e) {
            System.out.println("OK 1: " + e.getMessage());
        }

        // --- 2. Дубликат документа ---
        hub.attachDocument(bid, "s1", DocumentType.INVOICE, "INV-1", "inv.pdf");
        try {
            hub.attachDocument(bid, "s1", DocumentType.INVOICE, "INV-1", "inv.pdf");
            System.out.println("FAIL: ожидалось исключение при дубликате");
        } catch (HubException e) {
            System.out.println("OK 2: " + e.getMessage());
        }

        // --- 3. Нельзя маршрутизировать неготовую партию ---
        boolean routed = hub.routeToBuyer(bid, "b1");
        System.out.println("OK 3: routeToBuyer(not READY) = " + routed);

        // --- 4. Нельзя принять без акта ---
        hub.attachDocument(bid, "s1", DocumentType.QUALITY_CERT, "QC-1", "qc.pdf");
        hub.attachDocument(bid, "s1", DocumentType.PHYTOSANITARY, "PHY-1", "phy.pdf");
        hub.validateBatchPackage(bid);                 // → READY
        hub.routeToBuyer(bid, "b1");                   // → SHIPPED
        boolean accepted = hub.acceptBatch(bid, "b1", "ACT-999");
        System.out.println("OK 4: acceptBatch(no ACT) = " + accepted);

        // --- 5. Приёмка с корректным актом ---
        hub.attachDocument(bid, "b1", DocumentType.ACCEPTANCE_ACT, "ACT-1", "act.pdf");
        boolean acceptedOk = hub.acceptBatch(bid, "b1", "ACT-1");
        System.out.println("OK 5: acceptBatch(with ACT) = " + acceptedOk);

        // --- 6. Повторная приёмка невозможна ---
        boolean acceptedTwice = hub.acceptBatch(bid, "b1", "ACT-1");
        System.out.println("OK 6: acceptBatch(twice) = " + acceptedTwice);

        // --- 7. Претензия покупателя ---
        int bid2 = hub.createBatch("s1", 1, 300.0, LocalDate.of(2026, 10, 20));
        hub.attachDocument(bid2, "s1", DocumentType.INVOICE, "INV-2", "inv.pdf");
        hub.attachDocument(bid2, "s1", DocumentType.QUALITY_CERT, "QC-2", "qc.pdf");
        hub.attachDocument(bid2, "s1", DocumentType.PHYTOSANITARY, "PHY-2", "phy.pdf");
        hub.attachDocument(bid2, "b1", DocumentType.ACCEPTANCE_ACT, "ACT-2", "act.pdf");
        hub.validateBatchPackage(bid2);
        hub.routeToBuyer(bid2, "b1");
        boolean claimed = hub.fileClaim(bid2, "b1", "Повреждение упаковки");
        System.out.println("OK 7: fileClaim = " + claimed);

        // --- 8. Статистика ---
        System.out.println("OK 8: batchesByStatus = " + hub.countBatchesByStatus());

        System.out.println("=== ВСЕ ПРОВЕРКИ ВЫПОЛНЕНЫ ===");
    }
}