"""
ui_main.py - 메인 윈도우 및 대시보드 UI 모듈
애플리케이션의 메인 윈도우와 대시보드 화면을 정의합니다.
"""

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
    QStackedWidget, QLabel, QFrame, QScrollArea, QGridLayout
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QIcon

import database as db
from ui_components import DocumentManagementWidget, CATEGORY_NAMES


class DashboardWidget(QWidget):
    """대시보드 화면 위젯"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        self.refresh_statistics()
        
    def setup_ui(self):
        """대시보드 UI 설정"""
        main_layout = QVBoxLayout()
        main_layout.setSpacing(20)
        
        # 제목
        title_label = QLabel("📊 안전보건관리 대시보드")
        title_label.setFont(QFont("맑은 고딕", 18, QFont.Bold))
        title_label.setStyleSheet("color: #1976D2; padding: 10px;")
        main_layout.addWidget(title_label)
        
        # 통계 카드 영역
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        
        content_widget = QWidget()
        grid_layout = QGridLayout()
        grid_layout.setSpacing(15)
        
        # 통계 카드 생성
        self.stat_labels = {}
        cards = [
            ("total_ships", "🚢 총 선박 수", "#2196F3"),
            ("total_docs", "📄 총 문서 수", "#4CAF50"),
            ("risk_assessment", "⚠️ 위험성평가", "#FF9800"),
            ("education", "📚 안전보건교육", "#9C27B0"),
            ("subcontractor", "🤝 협력업체평가", "#00BCD4"),
            ("accident", "📋 사고및재발방지", "#E91E63"),
            ("opinion", "💬 종사자의견", "#795548"),
        ]
        
        for idx, (key, title, color) in enumerate(cards):
            card = self.create_stat_card(key, title, "0", color)
            row = idx // 3
            col = idx % 3
            grid_layout.addWidget(card, row, col)
        
        grid_layout.setRowStretch(3, 1)
        grid_layout.setColumnStretch(3, 1)
        
        content_widget.setLayout(grid_layout)
        scroll.setWidget(content_widget)
        
        main_layout.addWidget(scroll)
        
        # 하단 안내 문구
        info_label = QLabel(
            "💡 Tip: 좌측 메뉴에서 각 항목을 선택하여 문서를 관리할 수 있습니다.\n"
            "   PDF 파일을 등록하면 자동으로 분류되어 저장되며, 언제든 조회하고 열람할 수 있습니다."
        )
        info_label.setStyleSheet("color: gray; padding: 15px; background-color: #f5f5f5; border-radius: 5px;")
        info_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(info_label)
        
        self.setLayout(main_layout)
        
    def create_stat_card(self, key, title, value, color):
        """통계 카드 위젯 생성"""
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background-color: white;
                border: 2px solid {color};
                border-radius: 10px;
                padding: 15px;
            }}
            QFrame:hover {{
                background-color: #f0f8ff;
            }}
        """)
        card.setMinimumSize(200, 120)
        
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)
        
        title_label = QLabel(title)
        title_label.setFont(QFont("맑은 고딕", 11))
        title_label.setStyleSheet("color: #666;")
        title_label.setAlignment(Qt.AlignCenter)
        
        value_label = QLabel(value)
        value_label.setFont(QFont("맑은 고딕", 24, QFont.Bold))
        value_label.setStyleSheet(f"color: {color};")
        value_label.setAlignment(Qt.AlignCenter)
        
        self.stat_labels[key] = value_label
        
        layout.addWidget(title_label)
        layout.addWidget(value_label)
        
        card.setLayout(layout)
        return card
        
    def refresh_statistics(self):
        """통계 정보 새로고침"""
        stats = db.get_statistics()
        
        # 총 선박 수
        self.stat_labels["total_ships"].setText(str(stats['TotalShips']))
        
        # 총 문서 수
        self.stat_labels["total_docs"].setText(str(stats['TotalDocuments']))
        
        # 카테고리별 문서 수
        category_map = {
            'Risk_Assessment': 'risk_assessment',
            'Education': 'education',
            'Subcontractor': 'subcontractor',
            'Accident': 'accident',
            'Opinion': 'opinion'
        }
        
        for cat_en, key in category_map.items():
            self.stat_labels[key].setText(str(stats[cat_en]))


class MainWindow(QMainWindow):
    """메인 애플리케이션 윈도우"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("가나마린 선박 안전보건관리 프로그램 - Khana Safety Manager")
        self.setMinimumSize(1200, 800)
        self.resize(1200, 800)
        
        # 스타일시트 설정
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f5f5;
            }
            QPushButton {
                background-color: white;
                border: none;
                padding: 12px;
                text-align: left;
                font-size: 13px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #e3f2fd;
            }
            QPushButton:checked {
                background-color: #1976D2;
                color: white;
            }
        """)
        
        self.setup_ui()
        
    def setup_ui(self):
        """메인 UI 레이아웃 설정"""
        # 중앙 위젯
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 메인 레이아웃 (수평 분할)
        main_layout = QHBoxLayout()
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # 좌측 사이드바
        sidebar = self.create_sidebar()
        main_layout.addWidget(sidebar)
        
        # 우측 콘텐츠 영역
        content_area = self.create_content_area()
        main_layout.addWidget(content_area, 1)  # 나머지 공간 모두 사용
        
        central_widget.setLayout(main_layout)
        
    def create_sidebar(self):
        """좌측 사이드바 생성"""
        sidebar = QFrame()
        sidebar.setFixedWidth(220)
        sidebar.setStyleSheet("""
            QFrame {
                background-color: #2c3e50;
                border-right: 1px solid #bdc3c7;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(15, 20, 15, 20)
        
        # 로고 텍스트
        logo_label = QLabel("KHANA MARINE")
        logo_label.setFont(QFont("Arial Black", 16, QFont.Bold))
        logo_label.setStyleSheet("color: white; padding: 20px 10px;")
        logo_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(logo_label)
        
        # 구분선
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("background-color: #34495e;")
        line.setFixedHeight(2)
        layout.addWidget(line)
        
        # 메뉴 버튼들
        self.menu_buttons = []
        
        menu_items = [
            ("dashboard_btn", "🏠 대시보드"),
            ("risk_btn", "⚠️ 위험성평가 관리"),
            ("edu_btn", "📚 안전보건교육 관리"),
            ("sub_btn", "🤝 협력업체 안전관리"),
            ("accident_btn", "📋 사고 및 의견 관리"),
            ("law_btn", "⚖️ 법령이행 및 예산")
        ]
        
        for btn_name, text in menu_items:
            btn = QPushButton(text)
            btn.setCheckable(True)
            btn.clicked.connect(self.on_menu_clicked)
            layout.addWidget(btn)
            self.menu_buttons.append((btn_name, btn))
        
        # 첫 번째 버튼 (대시보드) 기본 선택
        self.menu_buttons[0][1].setChecked(True)
        
        layout.addStretch()
        
        # 하단 정보
        info_label = QLabel("Khana Safety Manager\nVer 1.0")
        info_label.setStyleSheet("color: #7f8c8d; font-size: 11px;")
        info_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(info_label)
        
        sidebar.setLayout(layout)
        return sidebar
        
    def create_content_area(self):
        """우측 콘텐츠 영역 생성 (QStackedWidget 사용)"""
        self.stacked_widget = QStackedWidget()
        self.stacked_widget.setStyleSheet("background-color: white;")
        
        # 페이지들 추가
        # 1. 대시보드
        self.dashboard = DashboardWidget()
        self.stacked_widget.addWidget(self.dashboard)
        
        # 2-6. 각 카테고리별 문서 관리 화면
        categories = [
            'Risk_Assessment',      # 위험성평가
            'Education',            # 안전보건교육
            'Subcontractor',        # 협력업체평가
            'Accident',             # 사고및재발방지 (사고 + 의견을 함께 관리)
            'Opinion'               # 종사의견
        ]
        
        self.doc_widgets = {}
        for category in categories:
            widget = DocumentManagementWidget(category)
            self.stacked_widget.addWidget(widget)
            self.doc_widgets[category] = widget
        
        # 6. 법령이행 및 예산 (간단한 안내 페이지)
        law_page = self.create_law_page()
        self.stacked_widget.addWidget(law_page)
        
        return self.stacked_widget
        
    def create_law_page(self):
        """법령이행 및 예산 페이지 (안내용)"""
        page = QWidget()
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)
        
        label = QLabel(
            "⚖️ 법령이행 및 예산 관리\n\n"
            "이 페이지는 중대재해처벌법 및 선원법 관련\n"
            "법령 이행 현황과 안전보건 예산 관리를 위한 공간입니다.\n\n"
            "※ 현재 버전에서는 문서 아카이브 기능에 집중되어 있으며,\n"
            "   차기 버전에서 예산 관리 기능이 추가될 예정입니다."
        )
        label.setFont(QFont("맑은 고딕", 14))
        label.setStyleSheet("color: #666; padding: 40px;")
        label.setAlignment(Qt.AlignCenter)
        
        layout.addWidget(label)
        page.setLayout(layout)
        return page
        
    def on_menu_clicked(self):
        """메뉴 버튼 클릭 시 처리"""
        sender = self.sender()
        
        # 모든 버튼 체크 해제
        for _, btn in self.menu_buttons:
            if btn != sender:
                btn.setChecked(False)
        
        # 클릭된 버튼 인덱스 찾기
        for idx, (btn_name, btn) in enumerate(self.menu_buttons):
            if btn == sender:
                self.stacked_widget.setCurrentIndex(idx)
                break
        
        # 대시보드인 경우 통계 새로고침
        if sender == self.menu_buttons[0][1]:
            self.dashboard.refresh_statistics()
