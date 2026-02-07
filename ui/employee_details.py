"""
Dialog de detalhes do funcionário
Mostra todos os documentos encontrados
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from .styles import AppStyles


class EmployeeDetailsDialog(QDialog):
    """Dialog que mostra detalhes dos documentos de um funcionário"""
    
    def __init__(self, employee_name, documents, parent=None):
        super().__init__(parent)
        self.employee_name = employee_name
        self.documents = documents
        self.init_ui()
        
    def init_ui(self):
        """Inicializa a interface"""
        self.setWindowTitle(f"Detalhes - {self.employee_name}")
        self.setMinimumSize(800, 500)
        
        layout = QVBoxLayout()
        layout.setSpacing(16)
        layout.setContentsMargins(24, 24, 24, 24)
        
        # Header
        header = self._create_header()
        layout.addWidget(header)
        
        # Tabela de documentos
        table = self._create_documents_table()
        layout.addWidget(table, 1)
        
        # Botão fechar
        close_btn = QPushButton("Fechar")
        close_btn.setFixedHeight(48)
        close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        close_btn.setStyleSheet(AppStyles.get_button_primary())
        close_btn.clicked.connect(self.accept)
        
        layout.addWidget(close_btn)
        self.setLayout(layout)
        self.setStyleSheet(AppStyles.get_main_window())
        
    def _create_header(self):
        """Cria cabeçalho do dialog"""
        header = QLabel(f"👤 {self.employee_name}")
        header.setFont(QFont(AppStyles.FONT_FAMILY, 20, QFont.Weight.Bold))
        header.setStyleSheet(AppStyles.get_header_title())
        
        subtitle = QLabel(f"{len(self.documents)} documentos encontrados")
        subtitle.setFont(QFont(AppStyles.FONT_FAMILY, 12))
        subtitle.setStyleSheet(AppStyles.get_header_subtitle())
        
        header_widget = QVBoxLayout()
        header_widget.setSpacing(4)
        header_widget.addWidget(header)
        header_widget.addWidget(subtitle)
        
        container = QLabel()
        container.setLayout(header_widget)
        return container
        
    def _create_documents_table(self):
        """Cria tabela com documentos"""
        table = QTableWidget()
        table.setColumnCount(4)
        table.setHorizontalHeaderLabels([
            "Tipo", "Período", "Arquivo Origem", "Página"
        ])
        
        # Estilo moderno
        table.setStyleSheet(f"""
            QTableWidget {{
                border: 1px solid {AppStyles.BORDER};
                border-radius: 12px;
                background-color: {AppStyles.SURFACE};
                gridline-color: {AppStyles.BORDER};
            }}
            
            QTableWidget::item {{
                padding: 12px;
                border-bottom: 1px solid {AppStyles.BORDER};
            }}
            
            QTableWidget::item:selected {{
                background-color: {AppStyles.PRIMARY_RED_ALPHA};
                color: {AppStyles.TEXT_PRIMARY};
            }}
            
            QHeaderView::section {{
                background-color: {AppStyles.PRIMARY_RED};
                color: white;
                padding: 12px;
                font-weight: 600;
                border: none;
            }}
            
            QHeaderView::section:first {{
                border-top-left-radius: 12px;
            }}
            
            QHeaderView::section:last {{
                border-top-right-radius: 12px;
            }}
        """)
        
        # Preencher dados
        table.setRowCount(len(self.documents))
        
        for i, doc in enumerate(self.documents):
            # Tipo - mostra ícone + nome completo
            doc_type = doc.get('tipo', 'DESCONHECIDO')
            if doc_type == 'HOLERITE':
                type_display = "📄 Holerite"
            elif doc_type == 'PONTO':
                type_display = "🕐 Cartão Ponto"
            else:
                type_display = f"❓ {doc_type}"
                
            type_item = QTableWidgetItem(type_display)
            type_item.setFont(QFont(AppStyles.FONT_FAMILY, 10, QFont.Weight.Bold))
            table.setItem(i, 0, type_item)
            
            # Período
            period_item = QTableWidgetItem(doc.get('period', 'N/A'))
            period_item.setFont(QFont(AppStyles.FONT_FAMILY, 10))
            table.setItem(i, 1, period_item)
            
            # Arquivo - pega nome do arquivo sem caminho completo
            from pathlib import Path
            source = doc.get('source_file', 'N/A')
            if source != 'N/A':
                source = Path(source).name
            file_item = QTableWidgetItem(source)
            file_item.setFont(QFont(AppStyles.FONT_FAMILY, 9))
            from PyQt6.QtGui import QColor
            file_item.setForeground(QColor(AppStyles.TEXT_SECONDARY))
            table.setItem(i, 2, file_item)
            
            # Página
            page = doc.get('page_index', 'N/A')
            page_display = f"Pág. {page + 1}" if isinstance(page, int) else str(page)
            page_item = QTableWidgetItem(page_display)
            page_item.setFont(QFont(AppStyles.FONT_FAMILY, 10))
            page_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            table.setItem(i, 3, page_item)
        
        # Ajustar colunas
        header = table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        
        table.verticalHeader().setVisible(False)
        table.setAlternatingRowColors(True)
        table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        
        return table
