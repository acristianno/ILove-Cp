"""
Employee Widget - Card de Funcionário
Componente individual para exibir dados de um funcionário
"""

import os
import tempfile
from pathlib import Path
from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QLabel, 
    QPushButton, QFileDialog, QMessageBox
)
from PyQt6.QtCore import QSize, Qt
from PyQt6.QtGui import QFont
from .styles import AppStyles


class EmployeeWidget(QWidget):
    """Widget customizado para exibir informações de um funcionário"""
    
    def __init__(self, employee_name, month_range, doc_count, parent=None):
        super().__init__(parent)
        self.employee_name = employee_name
        self.data = None
        self.setup_ui(employee_name, month_range, doc_count)
        
    def setup_ui(self, employee_name, month_range, doc_count):
        """Configura a interface do widget"""
        layout = QHBoxLayout()
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(12)
        
        # Informações do funcionário
        info_layout = self._create_info_section(employee_name, month_range, doc_count)
        layout.addLayout(info_layout, 1)
        
        # Botões de ação
        btn_ver, btn_baixar, btn_detalhes = self._create_action_buttons()
        layout.addWidget(btn_detalhes)
        layout.addWidget(btn_ver)
        layout.addWidget(btn_baixar)
        
        self.setLayout(layout)
        self.setStyleSheet(AppStyles.get_employee_card())
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        
        # Adicionar sombra moderna (depth)
        from PyQt6.QtWidgets import QGraphicsDropShadowEffect
        from PyQt6.QtGui import QColor
        
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(12)
        shadow.setXOffset(0)
        shadow.setYOffset(2)
        shadow.setColor(QColor(0, 0, 0, 20))
        self.setGraphicsEffect(shadow)
        
    def _create_info_section(self, employee_name, month_range, doc_count):
        """Cria seção de informação do funcionário"""
        info_layout = QVBoxLayout()
        info_layout.setSpacing(4)
        
        # Nome
        name_label = QLabel(f"👤 {employee_name}")
        name_label.setFont(QFont(AppStyles.FONT_FAMILY, 11, QFont.Weight.Bold))
        name_label.setStyleSheet(f"color: {AppStyles.TEXT_PRIMARY};")
        
        # Detalhes
        details_label = QLabel(f"📅 {month_range} • {doc_count} documentos")
        details_label.setFont(QFont(AppStyles.FONT_FAMILY, 10))
        details_label.setStyleSheet(f"color: {AppStyles.TEXT_SECONDARY};")
        
        info_layout.addWidget(name_label)
        info_layout.addWidget(details_label)
        
        return info_layout
    
    def _create_action_buttons(self):
        """Cria botões Ver, Baixar e Detalhes"""
        # Botão Detalhes
        btn_detalhes = QPushButton("📋 Detalhes")
        btn_detalhes.setFixedSize(100, 36)
        btn_detalhes.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_detalhes.setStyleSheet(
            AppStyles.get_button_action("#9C27B0", "#7B1FA2")  # Roxo
        )
        btn_detalhes.clicked.connect(self.show_details)
        
        # Botão Ver
        btn_ver = QPushButton("👁️ Ver")
        btn_ver.setFixedSize(90, 36)
        btn_ver.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_ver.setStyleSheet(
            AppStyles.get_button_action(AppStyles.ACCENT_BLUE, AppStyles.ACCENT_BLUE_DARK)
        )
        btn_ver.clicked.connect(self.preview_pdf)
        
        # Botão Baixar
        btn_baixar = QPushButton("📥 Baixar")
        btn_baixar.setFixedSize(90, 36)
        btn_baixar.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_baixar.setStyleSheet(
            AppStyles.get_button_action(AppStyles.PRIMARY_RED, AppStyles.PRIMARY_RED_DARK)
        )
        btn_baixar.clicked.connect(self.download_pdf)
        
        return btn_ver, btn_baixar, btn_detalhes
    
    def show_details(self):
        """Mostra dialog com detalhes do funcionário"""
        if self.data is None:
            QMessageBox.warning(self, "Aviso", "Nenhum dado disponível")
            return
            
        from .employee_details import EmployeeDetailsDialog
        
        # Converter DataFrame para lista de dicts
        documents = self.data.to_dict('records')
        
        # Ordenar: Ano ASC, Mês ASC, Tipo (Ponto antes de Holerite)
        def sort_key(doc):
            try:
                # Extrair mês e ano (MM/YYYY)
                period = doc.get('period', '00/0000')
                month, year = map(int, period.split('/'))
                
                # Prioridade do tipo: PONTO=0, Outros=1
                type_priority = 0 if doc.get('tipo') == 'PONTO' else 1
                
                return (year, month, type_priority)
            except:
                return (9999, 99, 1) # Fim da lista em caso de erro

        documents.sort(key=sort_key)
        
        dialog = EmployeeDetailsDialog(
            self.employee_name,
            documents,
            parent=self
        )
        dialog.exec()
    
    def set_data(self, employee_docs):
        """Define os dados do funcionário"""
        self.data = employee_docs
        
    def preview_pdf(self):
        """Abre preview do PDF no visualizador padrão do sistema"""
        if self.data is None:
            QMessageBox.warning(self, "Aviso", "Nenhum dado disponível")
            return
            
        try:
            from utils.pdf_processor import merge_employee_pdfs
            
            # Gerar PDF
            pdf_bytes = merge_employee_pdfs(self.data.to_dict('records'))
            
            # Criar nome para temp file
            employee_clean = self.employee_name.split('-')[1].strip().replace(' ', '-').upper()
            first_period = self.data.iloc[0]['period']
            year = first_period.split('/')[1]
            temp_filename = f"Preview_{employee_clean}_{year}.pdf"
            
            # Salvar temporariamente
            temp_path = os.path.join(tempfile.gettempdir(), temp_filename)
            with open(temp_path, 'wb') as f:
                f.write(pdf_bytes)
            
            # Abrir com visualizador padrão
            os.startfile(temp_path)
            
            QMessageBox.information(self, "Preview", 
                f"PDF aberto no visualizador padrão\n\n"
                f"Funcionário: {self.employee_name}\n"
                f"Período: {first_period.split('/')[0]}/{year}")
                
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao abrir preview:\n{str(e)}")
    
    def download_pdf(self):
        """Salva o PDF do funcionário"""
        if self.data is None:
            QMessageBox.warning(self, "Aviso", "Nenhum dado disponível")
            return
            
        try:
            from utils.pdf_processor import merge_employee_pdfs
            
            # Gerar nome padrão
            employee_clean = self.employee_name.split('-')[1].strip().replace(' ', '-').upper()
            first_period = self.data.iloc[0]['period']
            year = first_period.split('/')[1]
            default_name = f"Cartao-ponto_{employee_clean}_{year}.pdf"
            
            # Pedir local para salvar
            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "Salvar PDF",
                default_name,
                "PDF Files (*.pdf)"
            )
            
            if file_path:
                # Gerar e salvar PDF
                pdf_bytes = merge_employee_pdfs(self.data.to_dict('records'))
                with open(file_path, 'wb') as f:
                    f.write(pdf_bytes)
                    
                QMessageBox.information(self, "Sucesso", 
                    f"PDF salvo com sucesso:\n{Path(file_path).name}")
                
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao salvar PDF:\n{str(e)}")
