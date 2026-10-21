"""Тестовые сценарии для хаба обмена информацией."""

import shutil
import pytest
import greenhouse_hub as hub


@pytest.fixture(autouse=True)
def clean_env(tmp_path, monkeypatch):
    monkeypatch.setattr(hub, "DATA_DIR", str(tmp_path))
    monkeypatch.setattr(hub, "MESSAGES_FILE", str(tmp_path / "messages.json"))
    monkeypatch.setattr(hub, "CULTURES_FILE", str(tmp_path / "cultures.json"))
    monkeypatch.setattr(hub, "USERS_FILE", str(tmp_path / "users.json"))
    monkeypatch.setattr(hub, "BATCHES_FILE", str(tmp_path / "batches.json"))
    monkeypatch.setattr(hub, "DOCUMENTS_FILE", str(tmp_path / "documents.json"))
    monkeypatch.setattr(hub, "LOG_FILE", str(tmp_path / "hub.log"))
    hub.messages.clear()
    hub.cultures.clear()
    hub.users.clear()
    hub.batches.clear()
    hub.documents.clear()
    hub.used_tags.clear()
    hub.next_batch_id = 1
    hub.next_doc_id = 1
    hub.init_storage()
    yield
    shutil.rmtree(tmp_path, ignore_errors=True)


# ---------- Базовые тесты ----------

def test_register_user_ok():
    assert hub.register_user("u1", "Тест Тестов", "agronomist") is True
    assert "u1" in hub.users


def test_register_user_duplicate():
    hub.register_user("u1", "Тест Тестов", "agronomist")
    assert hub.register_user("u1", "Другой", "operator") is False


def test_register_user_invalid_role():
    assert hub.register_user("u2", "Тест", "hacker") is False


def test_add_culture_ok():
    assert hub.add_culture(1, "Томат", 24.0, 65.0, 90) is True
    assert 1 in hub.cultures


def test_publish_message_ok():
    hub.register_user("u1", "Тест", "agronomist")
    hub.add_culture(1, "Томат", 24.0, 65.0, 90)
    mid = hub.publish_message("u1", 1, "tag-1", "Тестовое сообщение", 24.0, 65.0)
    assert mid == 1


def test_publish_message_duplicate_tag():
    hub.register_user("u1", "Тест", "agronomist")
    hub.add_culture(1, "Томат", 24.0, 65.0, 90)
    hub.publish_message("u1", 1, "tag-1", "Первое", 24.0, 65.0)
    assert hub.publish_message("u1", 1, "tag-1", "Второе", 24.0, 65.0) is None


# ---------- Партии ----------

def test_create_batch_ok():
    hub.register_user("s1", "Поставщик", "supplier")
    hub.add_culture(1, "Томат", 24.0, 65.0, 90)
    bid = hub.create_batch("s1", 1, 500.0, "2026-10-15")
    assert bid == 1
    assert hub.batches[bid]["status"] == "CREATED"


def test_create_batch_not_supplier():
    hub.register_user("u1", "Не поставщик", "agronomist")
    hub.add_culture(1, "Томат", 24.0, 65.0, 90)
    assert hub.create_batch("u1", 1, 500.0, "2026-10-15") is None


def test_create_batch_invalid_volume():
    hub.register_user("s1", "Поставщик", "supplier")
    hub.add_culture(1, "Томат", 24.0, 65.0, 90)
    assert hub.create_batch("s1", 1, 0.0, "2026-10-15") is None


# ---------- Документы ----------

def _prepare_batch():
    hub.register_user("s1", "Поставщик", "supplier")
    hub.register_user("b1", "Покупатель", "buyer")
    hub.add_culture(1, "Томат", 24.0, 65.0, 90)
    bid = hub.create_batch("s1", 1, 500.0, "2026-10-15")
    return bid


def test_attach_document_ok():
    bid = _prepare_batch()
    did = hub.attach_document(bid, "s1", "INVOICE", "INV-1", "inv.pdf")
    assert did == 1
    assert hub.batches[bid]["status"] == "DOCS_PENDING"


def test_attach_document_wrong_role():
    bid = _prepare_batch()
    # Покупатель не может загружать накладную
    assert hub.attach_document(bid, "b1", "INVOICE", "INV-1", "inv.pdf") is None


def test_attach_document_duplicate():
    bid = _prepare_batch()
    hub.attach_document(bid, "s1", "INVOICE", "INV-1")
    assert hub.attach_document(bid, "s1", "INVOICE", "INV-1") is None


def test_validate_batch_incomplete():
    bid = _prepare_batch()
    hub.attach_document(bid, "s1", "INVOICE", "INV-1")
    val = hub.validate_batch_package(bid)
    assert val["complete"] is False
    assert "QUALITY_CERT" in val["missing"]


def test_validate_batch_complete():
    bid = _prepare_batch()
    hub.attach_document(bid, "s1", "INVOICE", "INV-1")
    hub.attach_document(bid, "s1", "QUALITY_CERT", "QC-1")
    hub.attach_document(bid, "s1", "PHYTOSANITARY", "PHY-1")
    hub.attach_document(bid, "b1", "ACCEPTANCE_ACT", "ACT-1")
    val = hub.validate_batch_package(bid)
    assert val["complete"] is True
    assert hub.batches[bid]["status"] == "READY"


# ---------- Маршрутизация и приёмка ----------

def _prepare_ready_batch():
    bid = _prepare_batch()
    hub.attach_document(bid, "s1", "INVOICE", "INV-1")
    hub.attach_document(bid, "s1", "QUALITY_CERT", "QC-1")
    hub.attach_document(bid, "s1", "PHYTOSANITARY", "PHY-1")
    hub.attach_document(bid, "b1", "ACCEPTANCE_ACT", "ACT-1")
    hub.validate_batch_package(bid)
    return bid


def test_route_to_buyer_ok():
    bid = _prepare_ready_batch()
    assert hub.route_to_buyer(bid, "b1") is True
    assert hub.batches[bid]["status"] == "SHIPPED"


def test_route_to_buyer_not_ready():
    bid = _prepare_batch()
    assert hub.route_to_buyer(bid, "b1") is False


def test_route_to_buyer_wrong_role():
    bid = _prepare_ready_batch()
    hub.register_user("u1", "Не покупатель", "agronomist")
    assert hub.route_to_buyer(bid, "u1") is False


def test_accept_batch_without_act():
    bid = _prepare_batch()
    hub.attach_document(bid, "s1", "INVOICE", "INV-1")
    hub.attach_document(bid, "s1", "QUALITY_CERT", "QC-1")
    hub.attach_document(bid, "s1", "PHYTOSANITARY", "PHY-1")
    hub.validate_batch_package(bid)
    hub.route_to_buyer(bid, "b1")
    # Акта нет — приёмка должна провалиться
    assert hub.accept_batch(bid, "b1", "ACT-1") is False


def test_accept_batch_ok():
    bid = _prepare_ready_batch()
    hub.route_to_buyer(bid, "b1")
    assert hub.accept_batch(bid, "b1", "ACT-1") is True
    assert hub.batches[bid]["status"] == "ACCEPTED"


def test_file_claim_ok():
    bid = _prepare_ready_batch()
    hub.route_to_buyer(bid, "b1")
    assert hub.file_claim(bid, "b1", "Повреждение упаковки") is True
    assert hub.batches[bid]["status"] == "CLAIMED"


def test_file_claim_wrong_buyer():
    bid = _prepare_ready_batch()
    hub.route_to_buyer(bid, "b1")
    hub.register_user("b2", "Другой покупатель", "buyer")
    assert hub.file_claim(bid, "b2", "Причина") is False


# ---------- История и статистика ----------

def test_batch_history():
    bid = _prepare_ready_batch()
    hub.publish_message("s1", 1, "batch-tag", "Агроконтекст", 24.0, 65.0, batch_id=bid)
    hist = hub.get_batch_history(bid)
    assert hist["batch"]["id"] == bid
    assert len(hist["documents"]) == 4
    assert len(hist["messages"]) == 1


def test_count_batches_by_status():
    bid = _prepare_ready_batch()
    stats = hub.count_batches_by_status()
    assert stats.get("READY", 0) == 1