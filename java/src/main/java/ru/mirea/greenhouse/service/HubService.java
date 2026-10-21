package ru.mirea.greenhouse.service;

import ru.mirea.greenhouse.model.*;

import java.time.LocalDate;
import java.util.List;
import java.util.Map;

/** Интерфейс хаба обмена информацией. */
public interface HubService {
    // Пользователи и справочники
    boolean registerUser(User user);
    boolean addCulture(Culture culture);

    // Сообщения
    Message publishMessage(String authorLogin, int cultureId, String tag,
                           String text, Double temperature, Double humidity,
                           Integer batchId);
    List<Message> findByCulture(int cultureId);
    List<Message> findByTag(String tag);
    List<Message> findByPeriod(LocalDate start, LocalDate end);
    List<Message> filterByConditions(double tMin, double tMax,
                                     double hMin, double hMax);
    List<Message> findByBatch(int batchId);

    // Партии
    int createBatch(String supplierLogin, int cultureId,
                    double volumeKg, LocalDate harvestDate);
    int attachDocument(int batchId, String uploaderLogin,
                       DocumentType type, String number, String filePath);
    ValidationResult validateBatchPackage(int batchId);
    boolean routeToBuyer(int batchId, String buyerLogin);
    boolean acceptBatch(int batchId, String buyerLogin, String actNumber);
    boolean fileClaim(int batchId, String buyerLogin, String reason);

    // Аналитика
    Map<String, Integer> countByAuthor();
    Map<String, Integer> countByCulture();
    Map<BatchStatus, Long> countBatchesByStatus();
}