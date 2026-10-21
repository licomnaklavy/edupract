-- 1. Сообщения по культуре "Томат"
SELECT m.id, m.created_at, u.full_name, t.name AS tag, m.text,
       m.temperature, m.humidity, m.batch_id
FROM messages m
JOIN users u ON u.login = m.author
JOIN cultures c ON c.id = m.culture_id
JOIN tags t ON t.id = m.tag_id
WHERE c.name = 'Томат'
ORDER BY m.created_at DESC;

-- 2. Фильтр по температуре и влажности
SELECT m.id, m.text, m.temperature, m.humidity
FROM messages m
WHERE m.temperature BETWEEN 22 AND 25
  AND m.humidity BETWEEN 60 AND 75
ORDER BY m.created_at DESC;

-- 3. Статистика по авторам
SELECT u.full_name, COUNT(*) AS messages_count
FROM messages m
JOIN users u ON u.login = m.author
GROUP BY u.full_name
ORDER BY messages_count DESC;

-- 4. Статистика по культурам
SELECT c.name, COUNT(*) AS messages_count
FROM messages m
JOIN cultures c ON c.id = m.culture_id
GROUP BY c.name
ORDER BY messages_count DESC;

-- 5. Сообщения с отклонениями от оптимальных показателей
SELECT m.id, c.name, m.temperature, c.optimal_temp,
       m.humidity, c.optimal_humidity,
       (m.temperature - c.optimal_temp) AS delta_temp,
       (m.humidity - c.optimal_humidity) AS delta_hum
FROM messages m
JOIN cultures c ON c.id = m.culture_id
WHERE ABS(m.temperature - c.optimal_temp) > 3
   OR ABS(m.humidity - c.optimal_humidity) > 10
ORDER BY ABS(m.temperature - c.optimal_temp) DESC;

-- 6. Партии с комплектностью документов
SELECT b.id AS batch, c.name AS culture, b.volume_kg, b.status,
       COUNT(d.id) AS docs_total,
       COUNT(*) FILTER (WHERE d.type = 'INVOICE')        AS invoices,
       COUNT(*) FILTER (WHERE d.type = 'QUALITY_CERT')   AS quality_certs,
       COUNT(*) FILTER (WHERE d.type = 'PHYTOSANITARY')  AS phyto_certs,
       COUNT(*) FILTER (WHERE d.type = 'ACCEPTANCE_ACT') AS acceptance_acts
FROM batches b
JOIN cultures c ON c.id = b.culture_id
LEFT JOIN documents d ON d.batch_id = b.id
GROUP BY b.id, c.name, b.volume_kg, b.status
ORDER BY b.created_at DESC;

-- 7. Партии с претензиями
SELECT b.id, c.name, b.supplier, b.buyer, b.status,
       d.number AS claim_number, d.uploaded_at
FROM batches b
JOIN cultures c ON c.id = b.culture_id
LEFT JOIN documents d ON d.batch_id = b.id AND d.type = 'CLAIM'
WHERE b.status = 'CLAIMED'
ORDER BY b.created_at DESC;

-- 8. Статистика партий по статусам
SELECT status, COUNT(*) AS cnt
FROM batches
GROUP BY status
ORDER BY cnt DESC;

-- 9. Партии, готовые к отгрузке (READY)
SELECT b.id, c.name, b.volume_kg, b.harvest_date, b.supplier
FROM batches b
JOIN cultures c ON c.id = b.culture_id
WHERE b.status = 'READY'
ORDER BY b.harvest_date;

-- 10. Полная история партии (пример для batch_id = 1)
SELECT 'document' AS kind, d.uploaded_at AS event_time,
       d.type::text AS event, d.number AS details
FROM documents d WHERE d.batch_id = 1
UNION ALL
SELECT 'message', m.created_at, 'message',
       CONCAT(u.full_name, ': ', LEFT(m.text, 50))
FROM messages m JOIN users u ON u.login = m.author
WHERE m.batch_id = 1
ORDER BY event_time;