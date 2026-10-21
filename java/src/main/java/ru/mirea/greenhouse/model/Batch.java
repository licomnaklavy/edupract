package ru.mirea.greenhouse.model;

import java.time.LocalDate;
import java.time.LocalDateTime;

/** Партия овощей. */
public class Batch {
    private final int id;
    private final String supplierLogin;
    private final int cultureId;
    private final double volumeKg;
    private final LocalDate harvestDate;
    private final LocalDateTime createdAt;
    private BatchStatus status;
    private String buyerLogin;

    public Batch(int id, String supplierLogin, int cultureId,
                 double volumeKg, LocalDate harvestDate) {
        this.id = id;
        this.supplierLogin = supplierLogin;
        this.cultureId = cultureId;
        this.volumeKg = volumeKg;
        this.harvestDate = harvestDate;
        this.status = BatchStatus.CREATED;
        this.createdAt = LocalDateTime.now();
    }

    public int getId() { return id; }
    public String getSupplierLogin() { return supplierLogin; }
    public int getCultureId() { return cultureId; }
    public double getVolumeKg() { return volumeKg; }
    public LocalDate getHarvestDate() { return harvestDate; }
    public LocalDateTime getCreatedAt() { return createdAt; }
    public BatchStatus getStatus() { return status; }
    public void setStatus(BatchStatus status) { this.status = status; }
    public String getBuyerLogin() { return buyerLogin; }
    public void setBuyerLogin(String buyerLogin) { this.buyerLogin = buyerLogin; }

    @Override
    public String toString() {
        return String.format("Batch{id=%d, supplier=%s, culture=%d, %.1f кг, %s, %s, buyer=%s}",
                id, supplierLogin, cultureId, volumeKg, harvestDate, status, buyerLogin);
    }
}