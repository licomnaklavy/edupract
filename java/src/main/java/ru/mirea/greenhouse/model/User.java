package ru.mirea.greenhouse.model;

import java.time.LocalDateTime;

/** Участник хаба обмена информацией. */
public class User {
    private final String login;
    private final String fullName;
    private final Role role;
    private final LocalDateTime registeredAt;

    public User(String login, String fullName, Role role) {
        this.login = login;
        this.fullName = fullName;
        this.role = role;
        this.registeredAt = LocalDateTime.now();
    }

    public String getLogin() { return login; }
    public String getFullName() { return fullName; }
    public Role getRole() { return role; }
    public LocalDateTime getRegisteredAt() { return registeredAt; }

    @Override
    public String toString() {
        return String.format("User{%s, %s, %s}", login, fullName, role);
    }
}