# poc_7418

JSON 파일을 데이터 저장소로 사용하는 CRUD(Create, Read, Update, Delete) 콘솔 애플리케이션입니다.

## 기능

- **Create**: 이름, 전화번호, 이메일을 입력받아 `data.json`에 새 데이터로 저장
- **Read**: 전체 목록 조회 및 id로 특정 데이터 조회
- **Update**: id로 데이터를 선택하여 원하는 필드만 수정 (엔터 시 기존 값 유지)
- **Delete**: id로 데이터를 선택하고 확인(y/n) 후 안전하게 삭제

## 실행 방법

```bash
python crud_app.py
```

실행 후 메뉴에서 번호를 선택해 기능을 사용합니다.

```
=== JSON CRUD 콘솔 애플리케이션 ===
1. Create - 데이터 추가
2. Read   - 전체 목록 조회
3. Read   - id로 조회
4. Update - 데이터 수정
5. Delete - 데이터 삭제
0. 종료
```

## 파일 구성

- `crud_app.py` — CRUD 로직 및 콘솔 메뉴
- `data.json` — 데이터가 저장되는 JSON 파일 (최초에는 빈 배열 `[]`)
