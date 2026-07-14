import json

import pytest

import crud_app


@pytest.fixture(autouse=True)
def isolated_data_file(tmp_path, monkeypatch):
    """각 테스트가 임시 data.json 파일을 사용하도록 격리한다."""
    data_file = tmp_path / "data.json"
    monkeypatch.setattr(crud_app, "DATA_FILE", str(data_file))
    return data_file


def make_inputs(monkeypatch, values):
    """input() 호출을 순서대로 values로 대체한다."""
    it = iter(values)
    monkeypatch.setattr("builtins.input", lambda prompt="": next(it))


# ---------- load_data / save_data ----------

def test_load_data_returns_empty_list_when_file_missing():
    assert crud_app.load_data() == []


def test_load_data_returns_empty_list_when_file_is_corrupted(isolated_data_file):
    isolated_data_file.write_text("not valid json", encoding="utf-8")
    assert crud_app.load_data() == []


def test_save_data_then_load_data_round_trip():
    data = [{"id": 1, "name": "Hong", "phone": "010", "email": "a@b.com"}]
    crud_app.save_data(data)
    assert crud_app.load_data() == data


# ---------- next_id / find_by_id ----------

def test_next_id_starts_at_one_for_empty_data():
    assert crud_app.next_id([]) == 1


def test_next_id_is_max_plus_one():
    data = [{"id": 1}, {"id": 5}, {"id": 3}]
    assert crud_app.next_id(data) == 6


def test_find_by_id_found():
    data = [{"id": 1, "name": "Hong"}, {"id": 2, "name": "Kim"}]
    assert crud_app.find_by_id(data, 2) == {"id": 2, "name": "Kim"}


def test_find_by_id_not_found():
    data = [{"id": 1, "name": "Hong"}]
    assert crud_app.find_by_id(data, 99) is None


# ---------- create_item ----------

def test_create_item_adds_new_record(monkeypatch):
    make_inputs(monkeypatch, ["Hong", "010-1234-5678", "hong@test.com"])
    crud_app.create_item()

    data = crud_app.load_data()
    assert len(data) == 1
    assert data[0] == {
        "id": 1,
        "name": "Hong",
        "phone": "010-1234-5678",
        "email": "hong@test.com",
    }


def test_create_item_increments_id(monkeypatch):
    crud_app.save_data([{"id": 1, "name": "Hong", "phone": "010", "email": "a@b.com"}])
    make_inputs(monkeypatch, ["Kim", "010-9999-0000", "kim@test.com"])
    crud_app.create_item()

    data = crud_app.load_data()
    assert len(data) == 2
    assert data[1]["id"] == 2
    assert data[1]["name"] == "Kim"


# ---------- update_item ----------

def test_update_item_changes_given_fields(monkeypatch):
    crud_app.save_data([{"id": 1, "name": "Hong", "phone": "010", "email": "a@b.com"}])
    make_inputs(monkeypatch, ["1", "Kim", "", ""])
    crud_app.update_item()

    data = crud_app.load_data()
    assert data[0]["name"] == "Kim"
    assert data[0]["phone"] == "010"
    assert data[0]["email"] == "a@b.com"


def test_update_item_blank_input_keeps_existing_values(monkeypatch):
    crud_app.save_data([{"id": 1, "name": "Hong", "phone": "010", "email": "a@b.com"}])
    make_inputs(monkeypatch, ["1", "", "", ""])
    crud_app.update_item()

    data = crud_app.load_data()
    assert data[0] == {"id": 1, "name": "Hong", "phone": "010", "email": "a@b.com"}


def test_update_item_nonexistent_id_leaves_data_unchanged(monkeypatch):
    original = [{"id": 1, "name": "Hong", "phone": "010", "email": "a@b.com"}]
    crud_app.save_data(original)
    make_inputs(monkeypatch, ["99"])
    crud_app.update_item()

    assert crud_app.load_data() == original


def test_update_item_non_numeric_id_leaves_data_unchanged(monkeypatch):
    original = [{"id": 1, "name": "Hong", "phone": "010", "email": "a@b.com"}]
    crud_app.save_data(original)
    make_inputs(monkeypatch, ["abc"])
    crud_app.update_item()

    assert crud_app.load_data() == original


# ---------- delete_item ----------

def test_delete_item_removes_record_when_confirmed(monkeypatch):
    crud_app.save_data([{"id": 1, "name": "Hong", "phone": "010", "email": "a@b.com"}])
    make_inputs(monkeypatch, ["1", "y"])
    crud_app.delete_item()

    assert crud_app.load_data() == []


def test_delete_item_keeps_record_when_not_confirmed(monkeypatch):
    original = [{"id": 1, "name": "Hong", "phone": "010", "email": "a@b.com"}]
    crud_app.save_data(original)
    make_inputs(monkeypatch, ["1", "n"])
    crud_app.delete_item()

    assert crud_app.load_data() == original


def test_delete_item_nonexistent_id_leaves_data_unchanged(monkeypatch):
    original = [{"id": 1, "name": "Hong", "phone": "010", "email": "a@b.com"}]
    crud_app.save_data(original)
    make_inputs(monkeypatch, ["99"])
    crud_app.delete_item()

    assert crud_app.load_data() == original
