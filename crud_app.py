import json
import os

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json")


def load_data():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError:
            return []

    if not isinstance(data, list):
        return []

    normalized = []
    for item in data:
        if not isinstance(item, dict) or "id" not in item:
            continue
        try:
            item["id"] = int(item["id"])
        except (TypeError, ValueError):
            continue
        normalized.append(item)
    return normalized


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def next_id(data):
    if not data:
        return 1
    return max(item["id"] for item in data) + 1


def find_by_id(data, item_id):
    for item in data:
        if item["id"] == item_id:
            return item
    return None


def create_item():
    data = load_data()
    name = input("이름: ").strip()
    phone = input("전화번호: ").strip()
    email = input("이메일: ").strip()

    item = {
        "id": next_id(data),
        "name": name,
        "phone": phone,
        "email": email,
    }
    data.append(item)
    save_data(data)
    print(f"[생성 완료] id={item['id']} 데이터가 저장되었습니다.\n")


def read_all():
    data = load_data()
    if not data:
        print("[조회] 저장된 데이터가 없습니다.\n")
        return
    print("\n[전체 목록]")
    for item in data:
        print(f"  id={item['id']} | 이름={item['name']} | 전화번호={item['phone']} | 이메일={item['email']}")
    print()


def read_one():
    data = load_data()
    key = input("조회할 id: ").strip()
    if not key.isdigit():
        print("[오류] id는 숫자여야 합니다.\n")
        return
    item = find_by_id(data, int(key))
    if item is None:
        print(f"[조회] id={key} 데이터를 찾을 수 없습니다.\n")
        return
    print(f"\n[조회 결과] id={item['id']} | 이름={item['name']} | 전화번호={item['phone']} | 이메일={item['email']}\n")


def update_item():
    data = load_data()
    key = input("수정할 id: ").strip()
    if not key.isdigit():
        print("[오류] id는 숫자여야 합니다.\n")
        return
    item = find_by_id(data, int(key))
    if item is None:
        print(f"[수정] id={key} 데이터를 찾을 수 없습니다.\n")
        return

    print(f"현재 값: 이름={item['name']}, 전화번호={item['phone']}, 이메일={item['email']}")
    print("수정할 필드를 선택하세요 (변경하지 않을 항목은 엔터).")

    name = input(f"새 이름 [{item['name']}]: ").strip()
    phone = input(f"새 전화번호 [{item['phone']}]: ").strip()
    email = input(f"새 이메일 [{item['email']}]: ").strip()

    if name:
        item["name"] = name
    if phone:
        item["phone"] = phone
    if email:
        item["email"] = email

    save_data(data)
    print(f"[수정 완료] id={item['id']} 데이터가 수정되었습니다.\n")


def delete_item():
    data = load_data()
    key = input("삭제할 id: ").strip()
    if not key.isdigit():
        print("[오류] id는 숫자여야 합니다.\n")
        return
    item = find_by_id(data, int(key))
    if item is None:
        print(f"[삭제] id={key} 데이터를 찾을 수 없습니다.\n")
        return

    confirm = input(f"id={item['id']} ({item['name']}) 데이터를 정말 삭제하시겠습니까? (y/n): ").strip().lower()
    if confirm != "y":
        print("[삭제 취소]\n")
        return

    data = [d for d in data if d["id"] != item["id"]]
    save_data(data)
    print(f"[삭제 완료] id={item['id']} 데이터가 삭제되었습니다.\n")


def print_menu():
    print("=== JSON CRUD 콘솔 애플리케이션 ===")
    print("1. Create - 데이터 추가")
    print("2. Read   - 전체 목록 조회")
    print("3. Read   - id로 조회")
    print("4. Update - 데이터 수정")
    print("5. Delete - 데이터 삭제")
    print("0. 종료")


def main():
    while True:
        print_menu()
        choice = input("선택: ").strip()

        if choice == "1":
            create_item()
        elif choice == "2":
            read_all()
        elif choice == "3":
            read_one()
        elif choice == "4":
            update_item()
        elif choice == "5":
            delete_item()
        elif choice == "0":
            print("프로그램을 종료합니다.")
            break
        else:
            print("[오류] 올바른 메뉴 번호를 입력하세요.\n")


if __name__ == "__main__":
    main()
