"""
database.py - SQLite 데이터베이스 관리 모듈
가나마린 선박 안전보건관리 프로그램의 데이터베이스 생성 및 관리를 담당합니다.
"""

import sqlite3
import os
from datetime import datetime

# 데이터베이스 파일 경로 (프로그램 실행 경로 기준)
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'safety_data.db')

# 5개 카테고리 정의
CATEGORIES = [
    'Risk_Assessment',      # 위험성평가
    'Education',            # 안전보건교육
    'Subcontractor',        # 협력업체평가
    'Accident',             # 사고및재발방지
    'Opinion'               # 종사자의견
]

def get_connection():
    """SQLite 데이터베이스 연결을 생성하고 반환합니다."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # 딕셔너리 형태로 결과 조회
    return conn

def init_database():
    """데이터베이스 및 테이블을 초기화합니다."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # 각 카테고리별로 테이블 생성
    for category in CATEGORIES:
        table_name = f"Table_{category}"
        query = f"""
        CREATE TABLE IF NOT EXISTS {table_name} (
            ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Category TEXT NOT NULL,
            ShipName TEXT NOT NULL,
            DocDate TEXT NOT NULL,
            Title TEXT NOT NULL,
            FilePath TEXT NOT NULL,
            CreatedAt TEXT NOT NULL
        )
        """
        cursor.execute(query)
    
    conn.commit()
    conn.close()
    print("데이터베이스 초기화 완료")

def insert_document(category, ship_name, doc_date, title, file_path):
    """문서 정보를 데이터베이스에 삽입합니다."""
    conn = get_connection()
    cursor = conn.cursor()
    
    table_name = f"Table_{category}"
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    query = f"""
    INSERT INTO {table_name} (Category, ShipName, DocDate, Title, FilePath, CreatedAt)
    VALUES (?, ?, ?, ?, ?, ?)
    """
    cursor.execute(query, (category, ship_name, doc_date, title, file_path, created_at))
    
    conn.commit()
    conn.close()
    return cursor.lastrowid

def get_documents_by_category(category, search_term=None):
    """카테고리별 문서 목록을 조회합니다. 검색어가 있으면 필터링합니다."""
    conn = get_connection()
    cursor = conn.cursor()
    
    table_name = f"Table_{category}"
    
    if search_term:
        query = f"""
        SELECT * FROM {table_name}
        WHERE ShipName LIKE ? OR Title LIKE ?
        ORDER BY DocDate DESC
        """
        search_pattern = f"%{search_term}%"
        cursor.execute(query, (search_pattern, search_pattern))
    else:
        query = f"SELECT * FROM {table_name} ORDER BY DocDate DESC"
        cursor.execute(query)
    
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_document_by_id(category, doc_id):
    """ID로 특정 문서를 조회합니다."""
    conn = get_connection()
    cursor = conn.cursor()
    
    table_name = f"Table_{category}"
    query = f"SELECT * FROM {table_name} WHERE ID = ?"
    cursor.execute(query, (doc_id,))
    
    row = cursor.fetchone()
    conn.close()
    return row

def delete_document(category, doc_id):
    """문서를 삭제합니다."""
    conn = get_connection()
    cursor = conn.cursor()
    
    table_name = f"Table_{category}"
    query = f"DELETE FROM {table_name} WHERE ID = ?"
    cursor.execute(query, (doc_id,))
    
    conn.commit()
    affected_rows = cursor.rowcount
    conn.close()
    return affected_rows > 0

def get_statistics():
    """대시보드용 통계 정보를 조회합니다."""
    conn = get_connection()
    cursor = conn.cursor()
    
    stats = {}
    
    # 각 카테고리별 문서 수 조회
    for category in CATEGORIES:
        table_name = f"Table_{category}"
        query = f"SELECT COUNT(*) as count FROM {table_name}"
        cursor.execute(query)
        result = cursor.fetchone()
        stats[category] = result['count'] if result else 0
    
    # 총 선박 수 조회 (모든 테이블에서 고유한 선박명 카운트)
    all_ships = set()
    for category in CATEGORIES:
        table_name = f"Table_{category}"
        query = f"SELECT DISTINCT ShipName FROM {table_name}"
        cursor.execute(query)
        rows = cursor.fetchall()
        for row in rows:
            all_ships.add(row['ShipName'])
    
    stats['TotalShips'] = len(all_ships)
    stats['TotalDocuments'] = sum(stats[cat] for cat in CATEGORIES)
    
    conn.close()
    return stats

if __name__ == "__main__":
    # 테스트용 실행
    init_database()
    print("데이터베이스 테스트 완료")
