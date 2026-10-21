package ru.mirea.greenhouse.model;

/** Роли участников хаба. */
public enum Role {
    AGRONOMIST("Агроном", "Отвечает за агротехнику и нормы"),
    OPERATOR("Оператор", "Вносит ежедневные показатели"),
    MANAGER("Менеджер", "Координирует задачи и отчётность"),
    SUPPLIER("Поставщик", "Формирует партии и загружает документы"),
    BUYER("Покупатель", "Принимает партии и подтверждает приёмку"),
    PRODUCT_OWNER("Владелец продукта", "Формирует требования хаба"),
    SCRUM_MASTER("Скрам-мастер", "Организует процессы команды");

    private final String title;
    private final String duty;

    Role(String title, String duty) {
        this.title = title;
        this.duty = duty;
    }

    public String getTitle() { return title; }
    public String getDuty() { return duty; }
}