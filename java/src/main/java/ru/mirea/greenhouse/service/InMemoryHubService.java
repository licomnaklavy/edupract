package ru.mirea.greenhouse.service;

import ru.mirea.greenhouse.exception.HubException;
import ru.mirea.greenhouse.model.*;

import java.time.LocalDate;
import java.util.*;
import java.util.stream.Collectors;

/** Реализация хаба в памяти. */
public class InMemoryHubService implements HubService {

    private final Map<String, User> users = new HashMap<>();
    private final Map<Integer, Culture> cultures = new HashMap<>();
    private final List<Message> messages = new ArrayList<>();
    private final Map<Integer, Batch> batches = new LinkedHashMap<>();
    private final List<Document> documents = new ArrayList<>();
    private final Set<String> usedTags = new HashSet<>();

    private int nextMessageId = 1;
    private int nextBatchId = 1;
    private int nextDocId = 1;

    // ---------- Пользователи и справочники ----------

    @Override
    public boolean registerUser(User user) {
        if (user == null || users.containsKey(user.getLogin())) return false;
        users.put(user.getLogin(), user);
        return true;
    }

    @Override
    public boolean addCulture(Culture culture) {
        if (culture == null || cultures.containsKey(culture.getId())) return false;
        cultures.put(culture.getId(), culture);
        return true;
    }

    // ---------- Сообщения ----------

    @Override
    public Message publishMessage(String authorLogin, int cultureId, String tag,
                                  String text, Double temperature, Double humidity,
                                  Integer batchId) {
        if (!users.containsKey(authorLogin))
            throw new HubException("Автор не найден: " + authorLogin);
        if (!cultures.containsKey(cultureId))
            throw new HubException("Культура не найдена: " + cultureId);
        if (text == null || text.trim().length() < 3)
            throw new HubException("Слишком короткий текст сообщения");
        if (usedTags.contains(tag))
            throw new HubException("Тег уже использован: " + tag);
        if (temperature != null && (temperature < -10 || temperature > 60))
            throw new HubException("Некорректная температура: " + temperature);
        if (humidity != null && (humidity < 0 || humidity > 100))
            throw new HubException("Некорректная влажность: " + humidity);
        if (batchId != null && !batches.containsKey(batchId))
            throw new HubException("Партия не найдена: " + batchId);

        Message m = new Message(nextMessageId++, authorLogin, cultureId, tag, text.trim(), temperature, humidity, batchId);
        messages.add(m);
        usedTags.add(tag);
        return m;
    }

    @Override
    public List<Message> findByCulture(int cultureId) {
        return messages.stream()
                .filter(m -> m.getCultureId() == cultureId)
                .collect(Collectors.toList());
    }

    @Override
    public List<Message> findByTag(String tag) {
        return messages.stream()
                .filter(m -> m.getTag().equals(tag))
                .collect(Collectors.toList());
    }

    @Override
    public List<Message> findByPeriod(LocalDate start, LocalDate end) {
        return messages.stream()
                .filter(m -> {
                    LocalDate d = m.getCreatedAt().toLocalDate();
                    return !d.isBefore(start) && !d.isAfter(end);
                })
                .collect(Collectors.toList());
    }

    @Override
    public List<Message> filterByConditions(double tMin, double tMax,
                                            double hMin, double hMax) {
        return messages.stream()
                .filter(m -> m.getTemperature() != null && m.getHumidity() != null)
                .filter(m -> m.getTemperature() >= tMin && m.getTemperature() <= tMax)
                .filter(m -> m.getHumidity() >= hMin && m.getHumidity() <= hMax)
                .collect(Collectors.toList());
    }

    @Override
    public List<Message> findByBatch(int batchId) {
        return messages.stream()
                .filter(m -> m.getBatchId() != null && m.getBatchId() == batchId)
                .collect(Collectors.toList());
    }

    // ---------- Партии ----------

    @Override
    public int createBatch(String supplierLogin, int cultureId,
                           double volumeKg, LocalDate harvestDate) {
        User u = users.get(supplierLogin);
        if (u == null || u.getRole() != Role.SUPPLIER)
            throw new HubException("Поставщик не найден или роль неверна: " + supplierLogin);
        if (!cultures.containsKey(cultureId))
            throw new HubException("Культура не найдена: " + cultureId);
        if (volumeKg <= 0)
            throw new HubException("Некорректный объём: " + volumeKg);

        int bid = nextBatchId++;
        Batch b = new Batch(bid, supplierLogin, cultureId, volumeKg, harvestDate);
        batches.put(bid, b);
        return bid;
    }

    @Override
    public int attachDocument(int batchId, String uploaderLogin,
                              DocumentType type, String number, String filePath) {
        Batch b = batches.get(batchId);
        if (b == null) throw new HubException("Партия не найдена: " + batchId);

        User u = users.get(uploaderLogin);
        if (u == null) throw new HubException("Пользователь не найден: " + uploaderLogin);

        if (!type.getAllowedRoles().contains(u.getRole()))
            throw new HubException("Роль " + u.getRole() + " не может загружать " + type);

        boolean duplicate = documents.stream().anyMatch(d ->
                d.getBatchId() == batchId
                        && d.getType() == type
                        && d.getNumber().equals(number));
        if (duplicate)
            throw new HubException("Дубликат документа " + type + " №" + number);

        int did = nextDocId++;
        documents.add(new Document(did, batchId, type, number, uploaderLogin, filePath));

        if (b.getStatus() == BatchStatus.CREATED) {
            b.setStatus(BatchStatus.DOCS_PENDING);
        }
        return did;
    }

    @Override
    public ValidationResult validateBatchPackage(int batchId) {
        Batch b = batches.get(batchId);
        if (b == null) throw new HubException("Партия не найдена: " + batchId);

        Set<DocumentType> present = documents.stream()
                .filter(d -> d.getBatchId() == batchId)
                .map(Document::getType)
                .collect(Collectors.toSet());

        Set<DocumentType> required = Arrays.stream(DocumentType.values())
                .filter(DocumentType::isRequired)
                .collect(Collectors.toSet());

        List<DocumentType> missing = required.stream()
                .filter(t -> !present.contains(t))
                .sorted()
                .collect(Collectors.toList());

        boolean complete = missing.isEmpty();
        if (complete && (b.getStatus() == BatchStatus.CREATED
                || b.getStatus() == BatchStatus.DOCS_PENDING)) {
            b.setStatus(BatchStatus.READY);
        }

        return new ValidationResult(batchId, complete,
                present.stream().sorted().collect(Collectors.toList()),
                missing);
    }

    @Override
    public boolean routeToBuyer(int batchId, String buyerLogin) {
        Batch b = batches.get(batchId);
        if (b == null) return false;
        if (b.getStatus() != BatchStatus.READY) return false;

        User buyer = users.get(buyerLogin);
        if (buyer == null || buyer.getRole() != Role.BUYER) return false;

        b.setBuyerLogin(buyerLogin);
        b.setStatus(BatchStatus.SHIPPED);
        return true;
    }

    @Override
    public boolean acceptBatch(int batchId, String buyerLogin, String actNumber) {
        Batch b = batches.get(batchId);
        if (b == null) return false;
        if (!Objects.equals(b.getBuyerLogin(), buyerLogin)) return false;
        if (b.getStatus() != BatchStatus.SHIPPED) return false;

        boolean hasAct = documents.stream().anyMatch(d ->
                d.getBatchId() == batchId
                        && d.getType() == DocumentType.ACCEPTANCE_ACT
                        && d.getNumber().equals(actNumber));
        if (!hasAct) return false;

        b.setStatus(BatchStatus.ACCEPTED);
        return true;
    }

    @Override
    public boolean fileClaim(int batchId, String buyerLogin, String reason) {
        Batch b = batches.get(batchId);
        if (b == null) return false;
        if (!Objects.equals(b.getBuyerLogin(), buyerLogin)) return false;
        if (b.getStatus() != BatchStatus.SHIPPED
                && b.getStatus() != BatchStatus.ACCEPTED) return false;

        b.setStatus(BatchStatus.CLAIMED);
        return true;
    }

    // ---------- Аналитика ----------

    @Override
    public Map<String, Integer> countByAuthor() {
        return messages.stream()
                .collect(Collectors.groupingBy(
                        Message::getAuthorLogin,
                        Collectors.summingInt(m -> 1)));
    }

    @Override
    public Map<String, Integer> countByCulture() {
        return messages.stream()
                .collect(Collectors.groupingBy(
                        m -> cultures.get(m.getCultureId()).getName(),
                        Collectors.summingInt(m -> 1)));
    }

    @Override
    public Map<BatchStatus, Long> countBatchesByStatus() {
        return batches.values().stream()
                .collect(Collectors.groupingBy(Batch::getStatus, Collectors.counting()));
    }
}