package ru.mirea.greenhouse.model;

/** Статусы жизненного цикла партии. */
public enum BatchStatus {
    CREATED,
    DOCS_PENDING,
    READY,
    SHIPPED,
    ACCEPTED,
    CLAIMED
}