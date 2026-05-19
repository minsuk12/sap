# 가나마린 선박 안전보건관리 프로그램
# Khana Safety Manager

중대재해처벌법 및 선원법 대응을 위한 선박 안전보건관리 문서 아카이브 시스템

## 📋 기능 개요

- **문서 아카이브 시스템**: PDF 스캔본을 분류하여 저장하고 관리
- **5 대 카테고리 관리**:
  - 위험성평가 (Risk Assessment)
  - 안전보건교육 (Education)
  - 협력업체평가 (Subcontractor)
  - 사고및재발방지 (Accident)
  - 종사자의견 (Opinion)

## 🛠️ 기술 스택

- **GUI**: PyQt5
- **데이터베이스**: SQLite
- **파일 관리**: os, shutil

## 📁 폴더 구조

```
khana_safety_manager/
├── main.py                 # 메인 실행 파일
├── database.py             # 데이터베이스 관리 모듈
├── ui_components.py        # 재사용 가능 UI 컴포넌트
├── ui_main.py              # 메인 윈도우 및 대시보드
├── requirements.txt        # Python 패키지 의존성
├── README.md               # 이 파일
└── PDF_Archive/            # 자동 생성되는 PDF 저장 폴더
    ├── Risk_Assessment/
    ├── Education/
    ├── Subcontractor/
    ├── Accident/
    └── Opinion/
```

## 🚀 설치 및 실행

### 1. Python 패키지 설치

```bash
pip install -r requirements.txt
```

### 2. 프로그램 실행

```bash
python main.py
```

### 3. PyInstaller 로 EXE 빌드 (Windows)

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "KhanaSafetyManager" main.py
```

빌드된 EXE 파일은 `dist/` 폴더에 생성됩니다.

## 📖 사용 방법

### 대시보드
- 총 선박 수 및 카테고리별 문서 등록 현황 확인

### 문서 등록
1. 좌측 메뉴에서 관리할 카테고리 선택
2. [새 문서(PDF) 등록] 버튼 클릭
3. 선박명, 일자, 제목 입력
4. [PDF 파일 선택] 으로 PDF 파일 선택
5. [저장] 클릭

### 문서 조회 및 열람
- 검색창에서 선박명 또는 제목으로 검색
- 테이블에서 문서를 더블클릭하거나 [문서 열기] 버튼으로 PDF 뷰어에서 열람

### 문서 삭제
- 삭제할 문서 선택 후 [삭제] 버튼 클릭
- DB 기록과 실제 파일 모두 삭제됨

## ⚙️ 데이터베이스 구조

각 카테고리별로 별도의 테이블이 생성되며, 구조는 동일합니다:

| 컬럼명 | 타입 | 설명 |
|--------|------|------|
| ID | INTEGER | 기본키 (자동증가) |
| Category | TEXT | 문서분류 |
| ShipName | TEXT | 선박명 |
| DocDate | TEXT | 평가/발생일자 |
| Title | TEXT | 문서제목 |
| FilePath | TEXT | 파일저장경로 |
| CreatedAt | TEXT | 등록일시 |

## 📝 주의사항

- 프로그램 실행 시 자동으로 `PDF_Archive` 폴더와 `safety_data.db` 파일이 생성됩니다.
- PDF 파일명은 `선박명_일자_랜덤숫자.pdf` 형식으로 저장됩니다.
- Windows 환경에서는 `os.startfile()` 을, macOS/Linux 에서는 `subprocess` 를 사용하여 파일을 엽니다.

## 🏢 회사 정보

**가나마린 주식회사 (Khana Marine Co., Ltd.)**

---

문의: 개발팀
