package ru.mirea.greenhouse.exception;

/** Исключение бизнес-логики хаба. */
public class HubException extends RuntimeException {
    public HubException(String message) {
        super(message);
    }
}