package ru.mirea.greenhouse.model;

import java.time.LocalDateTime;
import java.util.Objects;

/** Сообщение в хабе обмена информацией. */
public class Message {
    private final int id;
    private final String authorLogin;
    private final int cultureId;
    private final String tag;
    private final String text;
    private final Double temperature;
    private final Double humidity;
    private final Integer batchId;
    private final LocalDateTime createdAt;

    public Message(int id, String authorLogin, int cultureId, String tag,
                   String text, Double temperature, Double humidity,
                   Integer batchId) {
        this.id = id;
        this.authorLogin = authorLogin;
        this.cultureId = cultureId;
        this.tag = tag;
        this.text = text;
        this.temperature = temperature;
        this.humidity = humidity;
        this.batchId = batchId;
        this.createdAt = LocalDateTime.now();
    }

    public int getId() { return id; }
    public String getAuthorLogin() { return authorLogin; }
    public int getCultureId() { return cultureId; }
    public String getTag() { return tag; }
    public String getText() { return text; }
    public Double getTemperature() { return temperature; }
    public Double getHumidity() { return humidity; }
    public Integer getBatchId() { return batchId; }
    public LocalDateTime getCreatedAt() { return createdAt; }

    @Override
    public boolean equals(Object o) {
        if (this == o) return true;
        if (!(o instanceof Message)) return false;
        Message m = (Message) o;
        return id == m.id && Objects.equals(tag, m.tag);
    }

    @Override
    public int hashCode() { return Objects.hash(id, tag); }

    @Override
    public String toString() {
        return String.format("[%d] %s | %s | #%s | T=%s, H=%s | batch=%s | %s",
                id, createdAt, authorLogin, tag, temperature, humidity, batchId, text);
    }
}