import json
import csv
import os
from datetime import datetime, date
from typing import Optional

# ---------------------------------------------------------------------------
# Глобальные структуры данных
# ---------------------------------------------------------------------------

DATA_DIR = "data"
MESSAGES_FILE = os.path.join(DATA_DIR, "messages.json")
CULTURES_FILE = os.path.join(DATA_DIR, "cultures.json")
USERS_FILE = os.path.join(DATA_DIR, "users.json")
BATCHES_FILE = os.path.join(DATA_DIR, "batches.json")
DOCUMENTS_FILE = os.path.join(DATA_DIR, "documents.json")
LOG_FILE = os.path.join(DATA_DIR, "hub.log")

messages: list[dict] = []
cultures: dict[int, dict] = {}
users: dict[str, dict] = {}
batches: dict[int, dict] = {}
documents: list[dict] = []
used_tags: set[str] = set()

next_batch_id: int = 1
next_doc_id: int = 1

# Справочник типов документов
DOC_TYPES: dict[str, dict] = {
    "INVOICE":        {"title": "Накладная",                 "required": True,  "roles": {"supplier"}},
    "QUALITY_CERT":   {"title": "Сертификат качества",       "required": True,  "roles": {"supplier"}},
    "PHYTOSANITARY":  {"title": "Фитосанитарный сертификат", "required": True,  "roles": {"supplier"}},
    "ACCEPTANCE_ACT": {"title": "Акт приёмки",               "required": True,  "roles": {"buyer"}},
    "CLAIM":          {"title": "Претензия",                 "required": False, "roles": {"buyer"}},
    "AGRO_REPORT":    {"title": "Агроотчёт",                 "required": False, "roles": {"agronomist"}},
}

# Допустимые роли участников
ALLOWED_ROLES = {"agronomist", "operator", "manager", "supplier", "buyer"}


# ---------------------------------------------------------------------------
# Вспомогательные процедуры
# ---------------------------------------------------------------------------

def ensure_data_dir() -> None:
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)


def log_event(event: str) -> None:
    ensure_data_dir()
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{ts}] {event}\n")


def load_json(path: str, default):
    """Загрузка JSON с защитой от пустых и битых файлов."""
    if not os.path.exists(path):
        return default
    try:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if not content:
                return default
            return json.loads(content)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return default


def save_json(path: str, data) -> None:
    ensure_data_dir()
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def init_storage() -> None:
    global messages, cultures, users, batches, documents, used_tags
    global next_batch_id, next_doc_id

    messages = load_json(MESSAGES_FILE, [])
    cultures = {int(k): v for k, v in load_json(CULTURES_FILE, {}).items()}
    users = load_json(USERS_FILE, {})
    batches = {int(k): v for k, v in load_json(BATCHES_FILE, {}).items()}
    documents = load_json(DOCUMENTS_FILE, [])
    used_tags = {m["tag"] for m in messages if "tag" in m}

    next_batch_id = (max(batches.keys()) + 1) if batches else 1
    next_doc_id = (max(d["id"] for d in documents) + 1) if documents else 1

    log_event("Инициализация хранилища выполнена")


# ---------------------------------------------------------------------------
# Пользователи
# ---------------------------------------------------------------------------

def register_user(login: str, full_name: str, role: str) -> bool:
    """Регистрация участника хаба."""
    if login in users:
        log_event(f"Отказ регистрации: пользователь {login} уже существует")
        return False
    if role not in ALLOWED_ROLES:
        log_event(f"Отказ регистрации: недопустимая роль {role}")
        return False
    users[login] = {
        "login": login,
        "full_name": full_name,
        "role": role,
        "registered_at": datetime.now().isoformat(timespec="seconds"),
    }
    save_json(USERS_FILE, users)
    log_event(f"Зарегистрирован пользователь {login} ({role})")
    return True


# ---------------------------------------------------------------------------
# Справочник культур
# ---------------------------------------------------------------------------

def add_culture(culture_id: int, name: str, optimal_temp: float,
                optimal_humidity: float, growth_days: int) -> bool:
    if culture_id in cultures:
        log_event(f"Отказ: культура id={culture_id} уже есть")
        return False
    cultures[culture_id] = {
        "id": culture_id,
        "name": name,
        "optimal_temp": optimal_temp,
        "optimal_humidity": optimal_humidity,
        "growth_days": growth_days,
    }
    save_json(CULTURES_FILE, {str(k): v for k, v in cultures.items()})
    log_event(f"Добавлена культура {name} (id={culture_id})")
    return True


# ---------------------------------------------------------------------------
# Сообщения (агроконтекст)
# ---------------------------------------------------------------------------

def publish_message(author: str, culture_id: int, tag: str, text: str,
                    temperature: Optional[float] = None,
                    humidity: Optional[float] = None,
                    batch_id: Optional[int] = None) -> Optional[int]:
    """Публикация сообщения. Может быть привязано к партии."""
    if author not in users:
        log_event(f"Отказ публикации: автор {author} не найден")
        return None
    if culture_id not in cultures:
        log_event(f"Отказ публикации: культура id={culture_id} не найдена")
        return None
    if not text or len(text.strip()) < 3:
        log_event("Отказ публикации: слишком короткий текст")
        return None
    if tag in used_tags:
        log_event(f"Отказ публикации: тег {tag} уже использован")
        return None
    if temperature is not None and not (-10 <= temperature <= 60):
        log_event(f"Отказ публикации: некорректная температура {temperature}")
        return None
    if humidity is not None and not (0 <= humidity <= 100):
        log_event(f"Отказ публикации: некорректная влажность {humidity}")
        return None
    if batch_id is not None and batch_id not in batches:
        log_event(f"Отказ публикации: партия {batch_id} не найдена")
        return None

    msg_id = len(messages) + 1
    messages.append({
        "id": msg_id,
        "author": author,
        "culture_id": culture_id,
        "culture_name": cultures[culture_id]["name"],
        "tag": tag,
        "text": text.strip(),
        "temperature": temperature,
        "humidity": humidity,
        "batch_id": batch_id,
        "created_at": datetime.now().isoformat(timespec="seconds"),
    })
    used_tags.add(tag)
    save_json(MESSAGES_FILE, messages)
    log_event(f"Опубликовано сообщение id={msg_id} тег={tag}")
    return msg_id


def find_messages_by_culture(culture_id: int) -> list[dict]:
    return [m for m in messages if m["culture_id"] == culture_id]


def find_messages_by_tag(tag: str) -> list[dict]:
    return [m for m in messages if m["tag"] == tag]


def find_messages_by_period(start: date, end: date) -> list[dict]:
    result = []
    for m in messages:
        d = datetime.fromisoformat(m["created_at"]).date()
        if start <= d <= end:
            result.append(m)
    return result


def filter_by_conditions(temp_min: float, temp_max: float,
                         hum_min: float, hum_max: float) -> list[dict]:
    result = []
    for m in messages:
        t, h = m.get("temperature"), m.get("humidity")
        if t is None or h is None:
            continue
        if temp_min <= t <= temp_max and hum_min <= h <= hum_max:
            result.append(m)
    return result


def find_messages_by_batch(batch_id: int) -> list[dict]:
    return [m for m in messages if m.get("batch_id") == batch_id]


def check_deviation(culture_id: int, temperature: float,
                    humidity: float) -> dict:
    if culture_id not in cultures:
        return {"error": "culture_not_found"}
    c = cultures[culture_id]
    dt = temperature - c["optimal_temp"]
    dh = humidity - c["optimal_humidity"]
    status = "ok"
    if abs(dt) > 3 or abs(dh) > 10:
        status = "warning"
    if abs(dt) > 7 or abs(dh) > 20:
        status = "critical"
    return {
        "culture": c["name"],
        "delta_temp": round(dt, 2),
        "delta_humidity": round(dh, 2),
        "status": status,
    }


# ---------------------------------------------------------------------------
# Партии овощей
# ---------------------------------------------------------------------------

def create_batch(supplier: str, culture_id: int, volume_kg: float,
                 harvest_date: str) -> Optional[int]:
    """Поставщик создаёт партию овощей."""
    global next_batch_id
    if supplier not in users or users[supplier]["role"] != "supplier":
        log_event(f"Отказ: {supplier} не является поставщиком")
        return None
    if culture_id not in cultures:
        log_event(f"Отказ: культура {culture_id} не найдена")
        return None
    if volume_kg <= 0:
        log_event(f"Отказ: некорректный объём {volume_kg}")
        return None

    bid = next_batch_id
    next_batch_id += 1
    batches[bid] = {
        "id": bid,
        "supplier": supplier,
        "culture_id": culture_id,
        "culture_name": cultures[culture_id]["name"],
        "volume_kg": volume_kg,
        "harvest_date": harvest_date,
        "status": "CREATED",
        "buyer": None,
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    save_json(BATCHES_FILE, batches)
    log_event(f"Создана партия id={bid} ({cultures[culture_id]['name']}, {volume_kg} кг)")
    return bid


def attach_document(batch_id: int, uploader: str, doc_type: str,
                    number: str, file_path: str = "") -> Optional[int]:
    """Загрузка документа к партии."""
    global next_doc_id
    if batch_id not in batches:
        log_event(f"Отказ: партия {batch_id} не найдена")
        return None
    if uploader not in users:
        log_event(f"Отказ: пользователь {uploader} не найден")
        return None
    if doc_type not in DOC_TYPES:
        log_event(f"Отказ: неизвестный тип документа {doc_type}")
        return None

    role = users[uploader]["role"]
    if role not in DOC_TYPES[doc_type]["roles"]:
        log_event(f"Отказ: роль {role} не может загружать {doc_type}")
        return None

    # Запрет дубликатов по номеру в рамках партии и типа
    for d in documents:
        if (d["batch_id"] == batch_id and d["type"] == doc_type
                and d["number"] == number):
            log_event(f"Отказ: дубликат документа {doc_type} №{number}")
            return None

    did = next_doc_id
    next_doc_id += 1
    documents.append({
        "id": did,
        "batch_id": batch_id,
        "type": doc_type,
        "number": number,
        "uploader": uploader,
        "file_path": file_path,
        "status": "UPLOADED",
        "uploaded_at": datetime.now().isoformat(timespec="seconds"),
    })
    save_json(DOCUMENTS_FILE, documents)

    # Если партия была в статусе CREATED и появились документы — DOCS_PENDING
    if batches[batch_id]["status"] == "CREATED":
        batches[batch_id]["status"] = "DOCS_PENDING"
        save_json(BATCHES_FILE, batches)

    log_event(f"Документ id={did} ({doc_type}) загружен к партии {batch_id}")
    return did


def validate_batch_package(batch_id: int) -> dict:
    """Проверка комплектности обязательных документов по партии."""
    if batch_id not in batches:
        return {"error": "batch_not_found"}

    present_types = {d["type"] for d in documents if d["batch_id"] == batch_id}
    required = {t for t, meta in DOC_TYPES.items() if meta["required"]}
    missing = required - present_types
    complete = len(missing) == 0

    if complete and batches[batch_id]["status"] in ("CREATED", "DOCS_PENDING"):
        batches[batch_id]["status"] = "READY"
        save_json(BATCHES_FILE, batches)

    return {
        "batch_id": batch_id,
        "complete": complete,
        "present": sorted(present_types),
        "missing": sorted(missing),
    }


def route_to_buyer(batch_id: int, buyer: str) -> bool:
    """Маршрутизация пакета документов покупателю (только для READY-партии)."""
    if batch_id not in batches:
        return False
    b = batches[batch_id]
    if b["status"] != "READY":
        log_event(f"Отказ: партия {batch_id} не готова (status={b['status']})")
        return False
    if buyer not in users or users[buyer]["role"] != "buyer":
        log_event(f"Отказ: {buyer} не является покупателем")
        return False

    b["buyer"] = buyer
    b["status"] = "SHIPPED"
    save_json(BATCHES_FILE, batches)
    log_event(f"Партия {batch_id} направлена покупателю {buyer}")
    return True


def accept_batch(batch_id: int, buyer: str, act_number: str) -> bool:
    """Покупатель подтверждает приёмку актом."""
    if batch_id not in batches:
        return False
    b = batches[batch_id]
    if b["buyer"] != buyer or b["status"] != "SHIPPED":
        log_event(f"Отказ: партия {batch_id} не в статусе SHIPPED")
        return False

    has_act = any(
        d["batch_id"] == batch_id
        and d["type"] == "ACCEPTANCE_ACT"
        and d["number"] == act_number
        for d in documents
    )
    if not has_act:
        log_event(f"Отказ: для партии {batch_id} нет акта №{act_number}")
        return False

    b["status"] = "ACCEPTED"
    save_json(BATCHES_FILE, batches)
    log_event(f"Партия {batch_id} принята покупателем {buyer}")
    return True


def file_claim(batch_id: int, buyer: str, reason: str) -> bool:
    """Покупатель подаёт претензию."""
    if batch_id not in batches:
        return False
    b = batches[batch_id]
    if b["buyer"] != buyer or b["status"] not in ("SHIPPED", "ACCEPTED"):
        log_event(f"Отказ: претензия по партии {batch_id} невозможна")
        return False
    b["status"] = "CLAIMED"
    save_json(BATCHES_FILE, batches)
    log_event(f"Претензия по партии {batch_id}: {reason}")
    return True


def get_batch_history(batch_id: int) -> dict:
    """Полная история партии."""
    if batch_id not in batches:
        return {}
    return {
        "batch": batches[batch_id],
        "documents": [d for d in documents if d["batch_id"] == batch_id],
        "messages": find_messages_by_batch(batch_id),
    }


# ---------------------------------------------------------------------------
# Аналитика и отчёты
# ---------------------------------------------------------------------------

def count_messages_by_author() -> dict[str, int]:
    result: dict[str, int] = {}
    for m in messages:
        result[m["author"]] = result.get(m["author"], 0) + 1
    return result


def count_messages_by_culture() -> dict[str, int]:
    result: dict[str, int] = {}
    for m in messages:
        result[m["culture_name"]] = result.get(m["culture_name"], 0) + 1
    return result


def count_batches_by_status() -> dict[str, int]:
    result: dict[str, int] = {}
    for b in batches.values():
        result[b["status"]] = result.get(b["status"], 0) + 1
    return result


def export_to_csv(path: str) -> None:
    ensure_data_dir()
    fields = ["id", "author", "culture_name", "tag", "text",
              "temperature", "humidity", "batch_id", "created_at"]
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for m in messages:
            writer.writerow({k: m.get(k, "") for k in fields})
    log_event(f"Экспорт в CSV: {path}")


def export_batches_to_csv(path: str) -> None:
    ensure_data_dir()
    fields = ["id", "supplier", "culture_name", "volume_kg",
              "harvest_date", "status", "buyer", "created_at"]
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for b in batches.values():
            writer.writerow({k: b.get(k, "") for k in fields})
    log_event(f"Экспорт партий в CSV: {path}")


def print_message(m: dict) -> None:
    print(f"[{m['id']}] {m['created_at']} | {m['author']} | "
          f"{m['culture_name']} | #{m['tag']}")
    print(f"    {m['text']}")
    if m.get("temperature") is not None:
        print(f"    T={m['temperature']}°C, H={m['humidity']}%")
    if m.get("batch_id") is not None:
        print(f"    партия: {m['batch_id']}")
    print()


def print_batch(b: dict) -> None:
    print(f"Партия [{b['id']}] {b['culture_name']} | {b['volume_kg']} кг | "
          f"{b['harvest_date']} | status={b['status']} | "
          f"supplier={b['supplier']} | buyer={b['buyer']}")


# ---------------------------------------------------------------------------
# Демонстрация
# ---------------------------------------------------------------------------

def demo() -> None:
    init_storage()

    # Пользователи
    register_user("ivanov", "Иванов И.И.", "agronomist")
    register_user("petrova", "Петрова П.П.", "operator")
    register_user("sidorov", "Сидоров С.С.", "manager")
    register_user("teplica1", "Теплица №1", "supplier")
    register_user("set_market", "Сеть «Маркет»", "buyer")

    # Культуры
    add_culture(1, "Томат", 24.0, 65.0, 90)
    add_culture(2, "Огурец", 22.0, 70.0, 60)
    add_culture(3, "Перец", 25.0, 60.0, 120)

    # Сообщения (агроконтекст)
    publish_message("ivanov", 1, "tomato-temp-2026",
                    "Оптимальная температура для томатов подтверждена.",
                    temperature=24.5, humidity=66.0)
    publish_message("petrova", 2, "cucumber-humidity-2026",
                    "Повысили влажность до 72% — рост ускорился.",
                    temperature=22.3, humidity=72.0)

    # Партия от поставщика
    bid = create_batch("teplica1", 1, 500.0, "2026-10-15")
    print(f"Создана партия id={bid}")
    print_batch(batches[bid])

    # Агроном привязывает отчёт к партии
    publish_message("ivanov", 1, "batch1-agro-report",
                    "Партия соответствует нормам.",
                    temperature=24.2, humidity=65.5, batch_id=bid)

    # Поставщик загружает документы
    attach_document(bid, "teplica1", "INVOICE", "INV-2026-001", "docs/inv001.pdf")
    attach_document(bid, "teplica1", "QUALITY_CERT", "QC-2026-001", "docs/qc001.pdf")
    attach_document(bid, "teplica1", "PHYTOSANITARY", "PHY-2026-001", "docs/phy001.pdf")

    # Проверка комплектности
    val = validate_batch_package(bid)
    print("Комплектность:", val)

    # Маршрутизация покупателю
    route_to_buyer(bid, "set_market")
    print_batch(batches[bid])

    # Покупатель загружает акт приёмки
    attach_document(bid, "set_market", "ACCEPTANCE_ACT", "ACT-2026-001", "docs/act001.pdf")

    # Приёмка
    accept_batch(bid, "set_market", "ACT-2026-001")
    print_batch(batches[bid])

    # История партии
    hist = get_batch_history(bid)
    print("\nИстория партии:")
    print(json.dumps(hist, ensure_ascii=False, indent=2))

    # Статистика
    print("\nСтатусы партий:", count_batches_by_status())
    print("Сообщения по авторам:", count_messages_by_author())

    export_to_csv(os.path.join(DATA_DIR, "messages_export.csv"))
    export_batches_to_csv(os.path.join(DATA_DIR, "batches_export.csv"))


if __name__ == "__main__":
    demo()