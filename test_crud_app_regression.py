"""
Regression & Safety 테스트 (test.md 참고).

정상 흐름 위주의 test_crud_app.py와 달리, 이 파일은 경계값·비정상 입력·
손상된 데이터 파일 등 "공격적인" 상황에서 crud_app.py가 어떻게 반응하는지
검증한다. 크래시가 나는 항목은 pytest.raises로 "현재 동작"을 그대로 고정해
회귀 테스트로 남기고, test.md의 "발견된 이슈" 섹션에 기록한다.
"""

import json

import pytest

import crud_app


@pytest.fixture(autouse=True)
def isolated_data_file(tmp_path, monkeypatch):
    data_file = tmp_path / "data.json"
    monkeypatch.setattr(crud_app, "DATA_FILE", str(data_file))
    return data_file


def make_inputs(monkeypatch, values):
    it = iter(values)
    monkeypatch.setattr("builtins.input", lambda prompt="": next(it))


# =====================================================================
# R. Regression — 기존 정상 흐름이 계속 성립하는지 고정
# =====================================================================

def test_r1_full_crud_flow(monkeypatch):
    make_inputs(monkeypatch, ["Hong", "010-1111-2222", "hong@test.com"])
    crud_app.create_item()
    assert crud_app.load_data() == [
        {"id": 1, "name": "Hong", "phone": "010-1111-2222", "email": "hong@test.com"}
    ]

    make_inputs(monkeypatch, ["1"])
    crud_app.read_one()

    make_inputs(monkeypatch, ["1", "Hong2", "", ""])
    crud_app.update_item()
    assert crud_app.load_data()[0]["name"] == "Hong2"

    make_inputs(monkeypatch, ["1", "y"])
    crud_app.delete_item()
    assert crud_app.load_data() == []


def test_r2_ids_increase_sequentially(monkeypatch):
    for n in ["A", "B", "C"]:
        make_inputs(monkeypatch, [n, "010", "a@b.com"])
        crud_app.create_item()

    ids = [item["id"] for item in crud_app.load_data()]
    assert ids == [1, 2, 3]


def test_r3_id_not_reused_after_delete(monkeypatch):
    make_inputs(monkeypatch, ["A", "010", "a@b.com"])
    crud_app.create_item()
    make_inputs(monkeypatch, ["B", "010", "b@b.com"])
    crud_app.create_item()

    make_inputs(monkeypatch, ["1", "y"])
    crud_app.delete_item()

    make_inputs(monkeypatch, ["C", "010", "c@b.com"])
    crud_app.create_item()

    ids = [item["id"] for item in crud_app.load_data()]
    assert ids == [2, 3]


def test_r4_partial_update_preserves_other_fields(monkeypatch):
    crud_app.save_data([{"id": 1, "name": "Hong", "phone": "010", "email": "a@b.com"}])
    make_inputs(monkeypatch, ["1", "", "999", ""])
    crud_app.update_item()

    data = crud_app.load_data()
    assert data[0] == {"id": 1, "name": "Hong", "phone": "999", "email": "a@b.com"}


def test_r5_data_persists_across_load_calls():
    crud_app.save_data([{"id": 1, "name": "Hong", "phone": "010", "email": "a@b.com"}])
    assert crud_app.load_data() == crud_app.load_data()


def test_r6_missing_file_boots_empty():
    assert crud_app.load_data() == []


# =====================================================================
# S.1 입력값 경계/이상값
# =====================================================================

@pytest.mark.parametrize("bad_id", ["abc", "1.5", "-1", ""])
def test_s1_non_numeric_id_reports_error_no_crash(monkeypatch, bad_id, capsys):
    make_inputs(monkeypatch, [bad_id])
    crud_app.read_one()
    out = capsys.readouterr().out
    assert "숫자여야 합니다" in out


def test_s2_huge_id_treated_as_not_found(monkeypatch, capsys):
    make_inputs(monkeypatch, ["99999999999999999999"])
    crud_app.read_one()
    out = capsys.readouterr().out
    assert "찾을 수 없습니다" in out


def test_s3_empty_string_fields_are_stored_as_is(monkeypatch):
    make_inputs(monkeypatch, ["", "", ""])
    crud_app.create_item()
    data = crud_app.load_data()
    assert data[0]["name"] == ""
    assert data[0]["phone"] == ""
    assert data[0]["email"] == ""


def test_s4_whitespace_only_fields_are_stripped_to_empty(monkeypatch):
    make_inputs(monkeypatch, ["   ", "\t\t", "  \n  "])
    crud_app.create_item()
    data = crud_app.load_data()
    assert data[0]["name"] == ""
    assert data[0]["phone"] == ""
    assert data[0]["email"] == ""


def test_s5_very_long_string_is_stored_and_readable(monkeypatch):
    long_name = "A" * 10_000
    make_inputs(monkeypatch, [long_name, "010", "a@b.com"])
    crud_app.create_item()
    data = crud_app.load_data()
    assert len(data[0]["name"]) == 10_000


def test_s6_unicode_and_emoji_round_trip(monkeypatch):
    name = "홍길동🔥アイウエオ日本語"
    make_inputs(monkeypatch, [name, "010", "a@b.com"])
    crud_app.create_item()
    data = crud_app.load_data()
    assert data[0]["name"] == name


def test_s7_json_special_characters_do_not_corrupt_file(monkeypatch):
    tricky = '"quote" \\backslash\\ {brace} [bracket]\ttab'
    make_inputs(monkeypatch, [tricky, "010", "a@b.com"])
    crud_app.create_item()
    data = crud_app.load_data()
    assert data[0]["name"] == tricky


def test_s8_multiline_input_is_stored_verbatim(monkeypatch):
    multiline = "line1\nline2\nline3"
    make_inputs(monkeypatch, [multiline, "010", "a@b.com"])
    crud_app.create_item()
    data = crud_app.load_data()
    assert data[0]["name"] == multiline


@pytest.mark.parametrize("confirm_value", ["Y", "yes", "YES", " ", "n", "no", ""])
def test_s9_only_y_case_insensitive_confirms_delete(monkeypatch, confirm_value):
    """delete_item()은 입력을 strip().lower()하므로 'y'/'Y' 모두 삭제를 승인하지만
    'yes'처럼 y로 시작해도 정확히 일치하지 않으면 취소로 처리된다."""
    crud_app.save_data([{"id": 1, "name": "Hong", "phone": "010", "email": "a@b.com"}])
    make_inputs(monkeypatch, ["1", confirm_value])
    crud_app.delete_item()

    if confirm_value.strip().lower() == "y":
        assert crud_app.load_data() == []
    else:
        assert len(crud_app.load_data()) == 1


# =====================================================================
# S.2 파일 상태 공격
# =====================================================================

def test_s10_empty_file_falls_back_to_empty_list(isolated_data_file):
    isolated_data_file.write_text("", encoding="utf-8")
    assert crud_app.load_data() == []


def test_s11_malformed_json_falls_back_and_can_self_heal(isolated_data_file, monkeypatch):
    isolated_data_file.write_text("{not valid json,,,", encoding="utf-8")
    assert crud_app.load_data() == []

    make_inputs(monkeypatch, ["Hong", "010", "a@b.com"])
    crud_app.create_item()

    data = json.loads(isolated_data_file.read_text(encoding="utf-8"))
    assert data == [{"id": 1, "name": "Hong", "phone": "010", "email": "a@b.com"}]


def test_s12_json_object_instead_of_array_falls_back_to_empty_list(isolated_data_file):
    """
    fixed: data.json이 배열이 아니면(dict 등) load_data()가 빈 리스트로
    폴백하므로 next_id()는 크래시 없이 1을 반환한다.
    """
    isolated_data_file.write_text(json.dumps({"id": 1}), encoding="utf-8")
    data = crud_app.load_data()
    assert data == []
    assert crud_app.next_id(data) == 1


def test_s13_record_missing_id_key_is_skipped(isolated_data_file):
    """
    fixed: id 키가 없는 레코드는 load_data()가 조용히 걸러내므로
    next_id/find_by_id가 남은(정상) 레코드만 가지고 크래시 없이 동작한다.
    """
    isolated_data_file.write_text(
        json.dumps([{"name": "Hong"}, {"id": 2, "name": "Kim", "phone": "010", "email": "a@b.com"}]),
        encoding="utf-8",
    )
    data = crud_app.load_data()
    assert data == [{"id": 2, "name": "Kim", "phone": "010", "email": "a@b.com"}]
    assert crud_app.next_id(data) == 3


def test_s14_string_id_is_normalized_to_int_for_lookup(isolated_data_file):
    """
    fixed: id가 문자열 "1"로 저장돼 있어도 load_data()가 int로 정규화하므로
    find_by_id(data, 1)이 정상적으로 찾는다.
    """
    isolated_data_file.write_text(
        json.dumps([{"id": "1", "name": "Hong", "phone": "010", "email": "a@b.com"}]),
        encoding="utf-8",
    )
    data = crud_app.load_data()
    found = crud_app.find_by_id(data, 1)
    assert found is not None
    assert found["id"] == 1
    assert isinstance(found["id"], int)


# =====================================================================
# S.3 메뉴 / 제어 흐름 공격
# =====================================================================

@pytest.mark.parametrize("menu_input", ["99", "-1", "ㄱ", "", "  "])
def test_s18_out_of_range_menu_choice_reports_error_and_continues(monkeypatch, menu_input, capsys):
    make_inputs(monkeypatch, [menu_input, "0"])
    crud_app.main()
    out = capsys.readouterr().out
    assert "올바른 메뉴 번호" in out
    assert "프로그램을 종료합니다" in out


def test_s19_whitespace_only_menu_choice_is_treated_as_invalid(monkeypatch, capsys):
    make_inputs(monkeypatch, ["\t\n", "0"])
    crud_app.main()
    out = capsys.readouterr().out
    assert "올바른 메뉴 번호" in out


def test_s20_eof_during_menu_input_crashes(monkeypatch):
    """
    known limitation: 실제 터미널에서는 입력이 조기 종료되면 input()이
    EOFError를 던진다. 여기서는 input()을 이터레이터로 흉내내 같은 상황을
    StopIteration으로 재현한다 — main()이 이를 잡지 않아 그대로 전파(크래시)된다.
    """
    make_inputs(monkeypatch, [])
    with pytest.raises(StopIteration):
        crud_app.main()
