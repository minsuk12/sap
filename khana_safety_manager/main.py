"""
main.py - 가나마린 선박 안전보건관리 프로그램 메인 실행 파일
Khana Safety Manager - 중대재해처벌법 및 선원법 대응 문서 아카이브 시스템

실행 방법:
    python main.py

PyInstaller 로 EXE 빌드:
    pyinstaller --onefile --windowed --name "KhanaSafetyManager" --icon=icon.ico main.py
"""

import sys
import os

# PyQt5 임포트
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

# 프로젝트 모듈 임포트
import database as db
from ui_main import MainWindow


def create_archive_folders():
    """PDF 아카이브 폴더 구조를 생성합니다."""
    # 기본 디렉토리 (프로그램 실행 경로)
    base_dir = os.path.dirname(os.path.abspath(__file__))
    archive_root = os.path.join(base_dir, 'PDF_Archive')
    
    # 5 개 하위 폴더
    sub_folders = [
        'Risk_Assessment',      # 위험성평가
        'Education',            # 안전보건교육
        'Subcontractor',        # 협력업체평가
        'Accident',             # 사고및재발방지
        'Opinion'               # 종사자의견
    ]
    
    # 루트 폴더 생성
    os.makedirs(archive_root, exist_ok=True)
    
    # 하위 폴더들 생성
    for folder in sub_folders:
        folder_path = os.path.join(archive_root, folder)
        os.makedirs(folder_path, exist_ok=True)
    
    print(f"PDF 아카이브 폴더 생성 완료: {archive_root}")


def init_application():
    """애플리케이션 초기화"""
    print("=" * 60)
    print("가나마린 선박 안전보건관리 프로그램 (Khana Safety Manager)")
    print("=" * 60)
    
    # 1. 폴더 구조 생성
    create_archive_folders()
    
    # 2. 데이터베이스 초기화
    db.init_database()
    
    print("애플리케이션 초기화 완료\n")


def main():
    """메인 함수"""
    # 애플리케이션 초기화
    init_application()
    
    # Qt 애플리케이션 생성
    app = QApplication(sys.argv)
    app.setApplicationName("Khana Safety Manager")
    app.setOrganizationName("Khana Marine Co., Ltd.")
    
    # 글로벌 폰트 설정 (깔끔한 한글 폰트)
    font = QFont("맑은 고딕", 9)
    app.setFont(font)
    
    # 다크 모드 스타일 (선택사항 - 필요시 주석 해제)
    # app.setStyle('Fusion')
    
    # 메인 윈도우 생성 및 표시
    window = MainWindow()
    window.show()
    
    # 이벤트 루프 실행
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
