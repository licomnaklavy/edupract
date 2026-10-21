package ru.mirea.greenhouse.model;

import java.util.List;

/** Результат проверки комплектности пакета документов. */
public class ValidationResult {
    private final int batchId;
    private final boolean complete;
    private final List<DocumentType> present;
    private final List<DocumentType> missing;

    public ValidationResult(int batchId, boolean complete,
                            List<DocumentType> present,
                            List<DocumentType> missing) {
        this.batchId = batchId;
        this.complete = complete;
        this.present = present;
        this.missing = missing;
    }

    public int getBatchId() { return batchId; }
    public boolean isComplete() { return complete; }
    public List<DocumentType> getPresent() { return present; }
    public List<DocumentType> getMissing() { return missing; }

    @Override
    public String toString() {
        return "ValidationResult{batch=" + batchId + ", complete=" + complete +
                ", present=" + present + ", missing=" + missing + "}";
    }
}