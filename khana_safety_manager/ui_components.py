"""
ui_components.py - 재사용 가능한 UI 컴포넌트 모듈
문서 관리 화면, 다이얼로그 등 공통 UI 요소를 정의합니다.
"""

import os
import shutil
import random
import string
from datetime import datetime
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLineEdit, 
    QTableWidget, QTableWidgetItem, QDialog, QLabel, QComboBox,
    QDateEdit, QFileDialog, QMessageBox, QHeaderView, QGroupBox
)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont

import database as db

# 카테고리 매핑 (영문 -> 한글)
CATEGORY_NAMES = {
    'Risk_Assessment': '위험성평가',
    'Education': '안전보건교육',
    'Subcontractor': '협력업체평가',
    'Accident': '사고및재발방지',
    'Opinion': '종사자의견'
}

class DocumentRegisterDialog(QDialog):
    """새 문서를 등록하기 위한 다이얼로그"""
    
    def __init__(self, category, parent=None):
        super().__init__(parent)
        self.category = category
        self.selected_file_path = None
        self.setup_ui()
        
    def setup_ui(self):
        """다이얼로그 UI 설정"""
        self.setWindowTitle(f"새 문서 등록 - {CATEGORY_NAMES.get(self.category, self.category)}")
        self.setMinimumWidth(400)
        
        layout = QVBoxLayout()
        
        # 선박명 입력
        ship_layout = QHBoxLayout()
        ship_label = QLabel("선박명:")
        ship_label.setFixedWidth(80)
        self.ship_combo = QComboBox()
        self.ship_combo.setEditable(True)
        self.ship_combo.addItems([
            "가나호", "마리나호", "제1 가나마린", "제2 가나마린", 
            "KM Star", "KM Ocean", "KM Peace", "KM Hope"
        ])
        ship_layout.addWidget(ship_label)
        ship_layout.addWidget(self.ship_combo)
        layout.addLayout(ship_layout)
        
        # 일자 입력
        date_layout = QHBoxLayout()
        date_label = QLabel("일자:")
        date_label.setFixedWidth(80)
        self.date_edit = QDateEdit()
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setCalendarPopup(True)
        date_layout.addWidget(date_label)
        date_layout.addWidget(self.date_edit)
        layout.addLayout(date_layout)
        
        # 제목 입력
        title_layout = QHBoxLayout()
        title_label = QLabel("제목:")
        title_label.setFixedWidth(80)
        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText("문서 제목을 입력하세요")
        title_layout.addWidget(title_label)
        title_layout.addWidget(self.title_edit)
        layout.addLayout(title_layout)
        
        # PDF 파일 선택
        file_group = QGroupBox("PDF 파일 첨부")
        file_layout = QHBoxLayout()
        self.file_label = QLabel("선택된 파일 없음")
        self.file_label.setStyleSheet("color: gray;")
        select_btn = QPushButton("PDF 파일 선택")
        select_btn.clicked.connect(self.select_pdf_file)
        file_layout.addWidget(self.file_label)
        file_layout.addWidget(select_btn)
        file_group.setLayout(file_layout)
        layout.addWidget(file_group)
        
        # 저장/취소 버튼
        btn_layout = QHBoxLayout()
        save_btn = QPushButton("저장")
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        save_btn.clicked.connect(self.save_document)
        
        cancel_btn = QPushButton("취소")
        cancel_btn.clicked.connect(self.reject)
        
        btn_layout.addStretch()
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)
        
    def select_pdf_file(self):
        """PDF 파일 선택 다이얼로그 열기"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "PDF 파일 선택",
            "",
            "PDF Files (*.pdf);;All Files (*)"
        )
        
        if file_path:
            self.selected_file_path = file_path
            file_name = os.path.basename(file_path)
            self.file_label.setText(file_name)
            self.file_label.setStyleSheet("color: black; font-weight: bold;")
            
    def save_document(self):
        """문서 저장 로직"""
        ship_name = self.ship_combo.currentText().strip()
        doc_date = self.date_edit.date().toString("yyyy-MM-dd")
        title = self.title_edit.text().strip()
        
        # 유효성 검사
        if not ship_name:
            QMessageBox.warning(self, "경고", "선박명을 입력해주세요.")
            return
        
        if not title:
            QMessageBox.warning(self, "경고", "문서 제목을 입력해주세요.")
            return
        
        if not self.selected_file_path:
            QMessageBox.warning(self, "경고", "PDF 파일을 선택해주세요.")
            return
        
        if not os.path.exists(self.selected_file_path):
            QMessageBox.warning(self, "오류", "선택한 파일이 존재하지 않습니다.")
            return
        
        try:
            # 파일 복사 준비
            archive_dir = os.path.join(
                os.path.dirname(os.path.abspath(__file__)),
                'PDF_Archive',
                self.category
            )
            
            # 폴더 생성 (없으면)
            os.makedirs(archive_dir, exist_ok=True)
            
            # 새 파일명 생성: 선박명_일자_랜덤숫자.pdf
            random_str = ''.join(random.choices(string.digits, k=6))
            base_name = f"{ship_name}_{doc_date}_{random_str}.pdf"
            new_file_path = os.path.join(archive_dir, base_name)
            
            # 파일 복사
            shutil.copy2(self.selected_file_path, new_file_path)
            
            # DB에 정보 저장
            db.insert_document(
                category=self.category,
                ship_name=ship_name,
                doc_date=doc_date,
                title=title,
                file_path=new_file_path
            )
            
            QMessageBox.information(self, "완료", "문서가 성공적으로 등록되었습니다.")
            self.accept()
            
        except Exception as e:
            QMessageBox.critical(self, "오류", f"문서 저장 중 오류가 발생했습니다:\n{str(e)}")


class DocumentManagementWidget(QWidget):
    """문서 관리 화면 위젯 (공통 컴포넌트)"""
    
    def __init__(self, category, parent=None):
        super().__init__(parent)
        self.category = category
        self.setup_ui()
        self.load_documents()
        
    def setup_ui(self):
        """UI 레이아웃 설정"""
        main_layout = QVBoxLayout()
        main_layout.setSpacing(10)
        
        # 상단: 검색 및 등록 버튼
        top_layout = QHBoxLayout()
        
        # 검색 영역
        search_group = QGroupBox("검색")
        search_layout = QHBoxLayout()
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("선박명 또는 제목으로 검색")
        self.search_edit.returnPressed.connect(self.search_documents)
        
        search_btn = QPushButton("검색")
        search_btn.clicked.connect(self.search_documents)
        
        reset_btn = QPushButton("초기화")
        reset_btn.clicked.connect(self.reset_search)
        
        search_layout.addWidget(self.search_edit)
        search_layout.addWidget(search_btn)
        search_layout.addWidget(reset_btn)
        search_group.setLayout(search_layout)
        
        # 등록 버튼
        register_btn = QPushButton("새 문서(PDF) 등록")
        register_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                padding: 8px 16px;
                font-weight: bold;
                min-width: 150px;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
        """)
        register_btn.clicked.connect(self.open_register_dialog)
        
        top_layout.addWidget(search_group, 1)
        top_layout.addWidget(register_btn)
        
        main_layout.addLayout(top_layout)
        
        # 중앙: 테이블
        self.table_widget = QTableWidget()
        self.table_widget.setColumnCount(5)
        self.table_widget.setHorizontalHeaderLabels([
            "ID", "선박명", "일자", "문서제목", "파일경로"
        ])
        
        # 테이블 스타일 설정
        header = self.table_widget.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.Stretch)
        header.setSectionResizeMode(4, QHeaderView.Stretch)
        
        self.table_widget.setSelectionBehavior(QTableWidget.SelectRows)
        self.table_widget.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table_widget.setAlternatingRowColors(True)
        self.table_widget.doubleClicked.connect(self.open_selected_document)
        
        main_layout.addWidget(self.table_widget)
        
        # 하단: 버튼 영역
        bottom_layout = QHBoxLayout()
        
        open_btn = QPushButton("문서 열기")
        open_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF9800;
                color: white;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #F57C00;
            }
        """)
        open_btn.clicked.connect(self.open_selected_document)
        
        delete_btn = QPushButton("삭제")
        delete_btn.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #d32f2f;
            }
        """)
        delete_btn.clicked.connect(self.delete_selected_document)
        
        bottom_layout.addWidget(open_btn)
        bottom_layout.addWidget(delete_btn)
        bottom_layout.addStretch()
        
        main_layout.addLayout(bottom_layout)
        
        self.setLayout(main_layout)
        
    def load_documents(self, search_term=None):
        """문서 목록을 테이블에 로드합니다."""
        self.table_widget.setRowCount(0)
        
        documents = db.get_documents_by_category(self.category, search_term)
        
        for row_idx, doc in enumerate(documents):
            self.table_widget.insertRow(row_idx)
            
            id_item = QTableWidgetItem(str(doc['ID']))
            id_item.setTextAlignment(Qt.AlignCenter)
            self.table_widget.setItem(row_idx, 0, id_item)
            
            self.table_widget.setItem(row_idx, 1, QTableWidgetItem(doc['ShipName']))
            self.table_widget.setItem(row_idx, 2, QTableWidgetItem(doc['DocDate']))
            self.table_widget.setItem(row_idx, 3, QTableWidgetItem(doc['Title']))
            
            # 파일 경로는 축약하여 표시
            file_path = doc['FilePath']
            display_path = f"...{os.path.basename(file_path)}"
            path_item = QTableWidgetItem(display_path)
            path_item.setToolTip(file_path)  # 전체 경로 툴팁
            self.table_widget.setItem(row_idx, 4, path_item)
            
    def search_documents(self):
        """검색 수행"""
        search_term = self.search_edit.text().strip()
        self.load_documents(search_term if search_term else None)
        
    def reset_search(self):
        """검색 초기화"""
        self.search_edit.clear()
        self.load_documents()
        
    def open_register_dialog(self):
        """문서 등록 다이얼로그 열기"""
        dialog = DocumentRegisterDialog(self.category, self)
        if dialog.exec_() == QDialog.Accepted:
            self.load_documents()  # 새로고침
            
    def open_selected_document(self):
        """선택된 문서 열기"""
        current_row = self.table_widget.currentRow()
        if current_row < 0:
            QMessageBox.information(self, "알림", "문서를 선택해주세요.")
            return
        
        # ID 가져오기
        id_item = self.table_widget.item(current_row, 0)
        if not id_item:
            return
        
        doc_id = int(id_item.text())
        
        # DB에서 파일 경로 조회
        doc = db.get_document_by_id(self.category, doc_id)
        if not doc:
            QMessageBox.warning(self, "경고", "문서 정보를 찾을 수 없습니다.")
            return
        
        file_path = doc['FilePath']
        
        # 파일 존재 확인
        if not os.path.exists(file_path):
            QMessageBox.warning(
                self, 
                "경고", 
                f"파일을 찾을 수 없습니다:\n{file_path}\n\n파일이 이동되거나 삭제되었을 수 있습니다."
            )
            return
        
        # 파일 열기
        try:
            self.open_file(file_path)
        except Exception as e:
            QMessageBox.critical(self, "오류", f"파일을 여는 중 오류가 발생했습니다:\n{str(e)}")
            
    def open_file(self, file_path):
        """시스템 기본 프로그램으로 파일 열기"""
        import subprocess
        import platform
        
        system = platform.system()
        
        try:
            if system == 'Windows':
                os.startfile(file_path)
            elif system == 'Darwin':  # macOS
                subprocess.run(['open', file_path])
            else:  # Linux
                subprocess.run(['xdg-open', file_path])
        except Exception as e:
            raise Exception(f"파일 열기 실패: {str(e)}")
            
    def delete_selected_document(self):
        """선택된 문서 삭제"""
        current_row = self.table_widget.currentRow()
        if current_row < 0:
            QMessageBox.information(self, "알림", "삭제할 문서를 선택해주세요.")
            return
        
        # 확인 다이얼로그
        reply = QMessageBox.question(
            self,
            '삭제 확인',
            '선택한 문서를 삭제하시겠습니까?\n실제 파일도 삭제됩니다.',
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply != QMessageBox.Yes:
            return
        
        # ID 가져오기
        id_item = self.table_widget.item(current_row, 0)
        if not id_item:
            return
        
        doc_id = int(id_item.text())
        
        # DB에서 파일 경로 조회 (파일 삭제를 위해)
        doc = db.get_document_by_id(self.category, doc_id)
        if doc:
            file_path = doc['FilePath']
            # 파일 삭제 시도
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
            except Exception as e:
                print(f"파일 삭제 실패: {e}")
        
        # DB에서 삭제
        if db.delete_document(self.category, doc_id):
            QMessageBox.information(self, "완료", "문서가 삭제되었습니다.")
            self.load_documents()
        else:
            QMessageBox.warning(self, "오류", "문서 삭제에 실패했습니다.")
