package ru.mirea.greenhouse.model;

import java.time.LocalDateTime;

/** Документ, привязанный к партии. */
public class Document {
    private final int id;
    private final int batchId;
    private final DocumentType type;
    private final String number;
    private final String uploader;
    private final String filePath;
    private final LocalDateTime uploadedAt;

    public Document(int id, int batchId, DocumentType type, String number,
                    String uploader, String filePath) {
        this.id = id;
        this.batchId = batchId;
        this.type = type;
        this.number = number;
        this.uploader = uploader;
        this.filePath = filePath;
        this.uploadedAt = LocalDateTime.now();
    }

    public int getId() { return id; }
    public int getBatchId() { return batchId; }
    public DocumentType getType() { return type; }
    public String getNumber() { return number; }
    public String getUploader() { return uploader; }
    public String getFilePath() { return filePath; }
    public LocalDateTime getUploadedAt() { return uploadedAt; }

    @Override
    public String toString() {
        return String.format("Document{id=%d, batch=%d, %s №%s, by %s}",
                id, batchId, type, number, uploader);
    }
}