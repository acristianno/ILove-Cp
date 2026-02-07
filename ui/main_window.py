"""
Main Window - Janela Principal do Aplicativo
Gerencia interface e coordena processamento de PDFs
"""

from datetime import datetime
from pathlib import Path
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QLabel, QFileDialog, QListWidget, QListWidgetItem, QProgressBar,
    QTextEdit, QGroupBox, QSplitter
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont
from .employee_widget import EmployeeWidget
from .styles import AppStyles


class MainWindow(QMainWindow):
    """Janela principal da aplicação"""
    
    def __init__(self):
        super().__init__()
        self.processed_cache = {}  # Cache de arquivos processados
        self.all_processed_data = []  # Dados acumulados
        self.file_widgets = {}  # Widgets dos arquivos para validação
        self.batch_worker = None
        self.init_ui()
        
    def init_ui(self):
        """Inicializa a interface do usuário"""
        self.setWindowTitle("Eu ❤️ Cartão Ponto - Frimesa")
        self.setGeometry(100, 100, 1000, 700)
        
        # Definir ícone da janela e taskbar
        from utils.icon_utils import create_heart_icon
        self.setWindowIcon(create_heart_icon())
        
        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Layout principal
        main_layout = QVBoxLayout()
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Componentes
        main_layout.addWidget(self._create_header())
        main_layout.addWidget(self._create_progress_bar())
        main_layout.addWidget(self._create_content_section(), 1)
        
        central_widget.setLayout(main_layout)
        
        # Menu Bar
        self._create_menu_bar()
        
        self.setStyleSheet(AppStyles.get_main_window())
        
    def _create_header(self):
        """Cria o cabeçalho com layout de 2 colunas"""
        header = QWidget()
        header_layout = QHBoxLayout()
        header_layout.setSpacing(20)
        header_layout.setContentsMargins(0, 10, 0, 20)
        
        # COLUNA ESQUERDA: Título + Botão
        left_column = QWidget()
        left_layout = QVBoxLayout()
        left_layout.setSpacing(10)
        
        # Título
        title = QLabel("Eu ❤️ Cartão Ponto")
        title.setFont(QFont(AppStyles.FONT_FAMILY, 28, QFont.Weight.Bold))
        title.setStyleSheet(AppStyles.get_header_title())
        
        subtitle = QLabel("Organize holerites e cartões ponto por funcionário")
        subtitle.setFont(QFont(AppStyles.FONT_FAMILY, 13))
        subtitle.setStyleSheet(AppStyles.get_header_subtitle())
        
        # Botão menor (Azul agora)
        self.btn_select = QPushButton("📁 Adicionar PDFs")
        self.btn_select.setFixedHeight(45)
        self.btn_select.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_select.setFont(QFont(AppStyles.FONT_FAMILY, 11, QFont.Weight.Bold))
        self.btn_select.setStyleSheet(AppStyles.get_button_secondary())
        self.btn_select.clicked.connect(self.select_pdfs)
        
        # Botão Download All (Verde)
        self.btn_download_all = QPushButton("💾 Baixar Tudo ZIP")
        self.btn_download_all.setFixedHeight(45)
        self.btn_download_all.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_download_all.setFont(QFont(AppStyles.FONT_FAMILY, 11, QFont.Weight.Bold))
        self.btn_download_all.setStyleSheet(AppStyles.get_button_success())
        self.btn_download_all.clicked.connect(self.download_all)
        self.btn_download_all.setEnabled(False) # Começa desabilitado
        
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(10)
        buttons_layout.addWidget(self.btn_select)
        buttons_layout.addWidget(self.btn_download_all)
        
        left_layout.addWidget(title)
        left_layout.addWidget(subtitle)
        left_layout.addLayout(buttons_layout)
        left_layout.addStretch()
        left_column.setLayout(left_layout)
        
        # COLUNA DIREITA: Lista de arquivos
        right_column = QWidget()
        right_layout = QVBoxLayout()
        right_layout.setSpacing(8)
        
        files_label = QLabel("📂 Arquivos Adicionados")
        files_label.setFont(QFont(AppStyles.FONT_FAMILY, 11, QFont.Weight.Bold))
        files_label.setStyleSheet(f"color: {AppStyles.TEXT_SECONDARY};")
        
        # Lista de arquivos
        from PyQt6.QtWidgets import QScrollArea
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setMaximumHeight(120)
        scroll.setStyleSheet(f"""
            QScrollArea {{
                border: 1px solid {AppStyles.BORDER};
                border-radius: 8px;
                background-color: {AppStyles.SURFACE};
            }}
        """)
        
        self.files_list_widget = QWidget()
        self.files_list_layout = QVBoxLayout()
        self.files_list_layout.setSpacing(4)
        self.files_list_layout.setContentsMargins(8, 8, 8, 8)
        
        # Placeholder
        empty_label = QLabel("Nenhum arquivo adicionado")
        empty_label.setStyleSheet(f"color: {AppStyles.TEXT_TERTIARY}; padding: 20px;")
        empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.files_list_layout.addWidget(empty_label)
        
        self.files_list_widget.setLayout(self.files_list_layout)
        scroll.setWidget(self.files_list_widget)
        
        right_layout.addWidget(files_label)
        right_layout.addWidget(scroll)
        right_column.setLayout(right_layout)
        
        # Adicionar colunas ao header
        header_layout.addWidget(left_column, 1)
        header_layout.addWidget(right_column, 1)
        header.setLayout(header_layout)
        
        return header
    
    def _update_files_list(self, file_paths):
        """Atualiza a lista de arquivos adicionados (placeholder inicial)"""
        # Limpar layout
        while self.files_list_layout.count():
            item = self.files_list_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # Adicionar arquivos (sem validação ainda - será atualizado após processamento)
        self.file_widgets = {}  # Guardar referência para atualizar depois
        
        for path in file_paths:
            filename = Path(path).name
            
            # Container do arquivo
            file_container = QWidget()
            file_layout = QHBoxLayout()
            file_layout.setContentsMargins(8, 6, 8, 6)
            file_layout.setSpacing(8)
            
            # Nome do arquivo
            name_label = QLabel(f"📄 {filename}")
            name_label.setFont(QFont(AppStyles.FONT_FAMILY, 10))
            name_label.setStyleSheet(f"color: {AppStyles.TEXT_PRIMARY};")
            name_label.setWordWrap(True)
            
            # Status (será atualizado)
            status_label = QLabel("⏳ Aguardando...")
            status_label.setFont(QFont(AppStyles.FONT_FAMILY, 9))
            status_label.setStyleSheet(f"color: {AppStyles.TEXT_TERTIARY};")
            status_label.setMinimumWidth(150)
            
            file_layout.addWidget(name_label, 1)
            file_layout.addWidget(status_label)
            
            file_container.setLayout(file_layout)
            file_container.setStyleSheet(f"""
                QWidget {{
                    background-color: rgba(33, 150, 243, 0.05);
                    border-radius: 6px;
                    border-left: 3px solid {AppStyles.ACCENT_BLUE};
                }}
            """)
            
            self.files_list_layout.addWidget(file_container)
            self.file_widgets[path] = (file_container, status_label)
        
        self.files_list_layout.addStretch()
    
    def _update_file_status(self, file_path, pages, docs):
        """Atualiza status de um arquivo com validação"""
        if file_path not in self.file_widgets:
            return
        
        container, status_label = self.file_widgets[file_path]
        
        # Validação
        if pages == docs:
            # Sucesso
            status_text = f"✅ {pages} págs = {docs} docs"
            border_color = "#4CAF50"  # Verde
            status_color = "#2E7D32"
        else:
            # Aviso
            status_text = f"⚠️ {pages} págs ≠ {docs} docs"
            border_color = "#FF9800"  # Laranja
            status_color = "#E65100"
        
        status_label.setText(status_text)
        status_label.setStyleSheet(f"""
            color: {status_color};
            font-weight: 600;
        """)
        
        container.setStyleSheet(f"""
            QWidget {{
                background-color: rgba(76, 175, 80, 0.05);
                border-radius: 6px;
                border-left: 3px solid {border_color};
            }}
        """)
    
    def _create_menu_bar(self):
        """Cria barra de menu"""
        menubar = self.menuBar()
        menubar.setStyleSheet(f"""
            QMenuBar {{
                background-color: {AppStyles.SURFACE};
                color: {AppStyles.TEXT_PRIMARY};
                border-bottom: 1px solid {AppStyles.BORDER};
                padding: 4px;
            }}
            QMenuBar::item {{
                padding: 6px 12px;
                background-color: transparent;
            }}
            QMenuBar::item:selected {{
                background-color: {AppStyles.PRIMARY_RED_ALPHA};
                border-radius: 4px;
            }}
            QMenu {{
                background-color: {AppStyles.SURFACE};
                color: {AppStyles.TEXT_PRIMARY};
                border: 1px solid {AppStyles.BORDER};
                border-radius: 8px;
            }}
            QMenu::item {{
                padding: 8px 24px;
            }}
            QMenu::item:selected {{
                background-color: {AppStyles.PRIMARY_RED_ALPHA};
            }}
        """)
        
        # Menu Arquivo
        file_menu = menubar.addMenu("Arquivo")
        
        # Ação Resetar
        reset_action = file_menu.addAction("🔄 Resetar")
        reset_action.setShortcut("Ctrl+R")
        reset_action.triggered.connect(self.reset_all)
        
        file_menu.addSeparator()
        
        # Ação Sair
        exit_action = file_menu.addAction("❌ Sair")
        exit_action.setShortcut("Alt+F4")
        exit_action.triggered.connect(self.close)
    
    def reset_all(self):
        """Reseta todos os dados e interface"""
        from PyQt6.QtWidgets import QMessageBox
        
        reply = QMessageBox.question(
            self,
            "Confirmar Reset",
            "Deseja limpar todos os dados e recomeçar?\n\nIsso não afeta os PDFs originais.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            # Limpar cache
            self.processed_cache.clear()
            self.all_processed_data.clear()
            self.file_widgets.clear()
            
            # Limpar lista de funcionários
            self.employees_list.clear()
            
            # Limpar lista de arquivos
            while self.files_list_layout.count():
                item = self.files_list_layout.takeAt(0)
                if item.widget():
                    item.widget().deleteLater()
            
            # Reset progress bar
            self.progress_bar.setValue(0)
            self.progress_bar.hide()
            
            # Limpar logs
            self.log_text.clear()
            
            # Cancelar processo se estiver rodando
            if self.batch_worker is not None:
                self.batch_worker.cancel()
                self.batch_worker = None
            
            QMessageBox.information(self, "Resetado", "Todos os dados foram limpos com sucesso!")
    
    def _create_progress_bar(self):
        """Cria barra de progresso"""
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setStyleSheet(AppStyles.get_progress_bar())
        return self.progress_bar
    
    def _create_content_section(self):
        """Cria seção de conteúdo (lista + logs)"""
        splitter = QSplitter(Qt.Orientation.Vertical)
        
        # Lista de funcionários
        self.employees_group = QGroupBox("📋 Funcionários Encontrados")
        self.employees_group.setFont(QFont(AppStyles.FONT_FAMILY, 10, QFont.Weight.Bold))
        employees_layout = QVBoxLayout()
        
        self.employees_list = QListWidget()
        self.employees_list.setStyleSheet(AppStyles.get_list_widget())
        
        employees_layout.addWidget(self.employees_list)
        self.employees_group.setLayout(employees_layout)
        splitter.addWidget(self.employees_group)
        
        # Logs
        logs_group = QGroupBox("📝 Logs de Processamento")
        logs_group.setFont(QFont(AppStyles.FONT_FAMILY, 10, QFont.Weight.Bold))
        logs_layout = QVBoxLayout()
        
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(150)
        self.log_text.setStyleSheet(AppStyles.get_log_text())
        logs_layout.addWidget(self.log_text)
        logs_group.setLayout(logs_layout)
        
        splitter.addWidget(logs_group)
        splitter.setSizes([500, 150])
        
        return splitter
    
    def select_pdfs(self):
        """Abre diálogo para seleção de múltiplos PDFs"""
        file_paths, _ = QFileDialog.getOpenFileNames(
            self,
            "Selecionar PDFs (Ctrl+Click para múltiplos)",
            "",
            "PDF Files (*.pdf)"
        )
        
        if file_paths:
            self.process_pdfs_batch(file_paths)
    
    def process_pdfs_batch(self, pdf_paths):
        """Processa múltiplos PDFs em paralelo"""
        from utils.batch_processor import BatchPDFProcessorThread
        
        # Atualizar lista de arquivos no header
        self._update_files_list(pdf_paths)
        
        self.log_text.clear()
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.progress_bar.setFormat("📂 Preparando...")
        self.btn_select.setEnabled(False)
        
        # Criar thread de processamento batch
        self.batch_worker = BatchPDFProcessorThread(pdf_paths, self.processed_cache)
        self.batch_worker.phase_changed.connect(self.on_phase_changed)
        self.batch_worker.overall_progress.connect(self.on_overall_progress)
        self.batch_worker.file_completed.connect(self.on_file_completed)
        self.batch_worker.log.connect(self.add_log)
        self.batch_worker.all_completed.connect(self.on_batch_finished)
        self.batch_worker.error.connect(self.on_file_error)
        self.batch_worker.start()
    
    def on_file_completed(self, result):
        """Callback quando um arquivo é processado"""
        if result.get('success'):
            file_path = result['file_path']
            pages = result.get('page_count', 0)
            docs = result.get('doc_count', 0)
            self._update_file_status(file_path, pages, docs)
    
    def on_phase_changed(self, phase_name, progress):
        """Atualiza a fase atual do processamento"""
        self.progress_bar.setValue(progress)
        self.progress_bar.setFormat(f"{phase_name} - {progress}%")
    
    def on_overall_progress(self, current, total):
        """Atualiza progresso geral (usado dentro da fase de processamento)"""
        # O progresso detalhado é gerenciado pelo phase_changed
        pass
    
    def on_file_error(self, filename, error):
        """Callback para erro em arquivo"""
        pass  # Log já feito pelo worker
    
    def download_all(self):
        """Baixa todos os arquivos processados em um ZIP"""
        from PyQt6.QtWidgets import QApplication, QMessageBox
        
        if not hasattr(self, 'all_processed_data') or not self.all_processed_data:
            QMessageBox.warning(self, "Aviso", "Nenhum dado para baixar")
            return
            
        # Dialog para salvar
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Salvar ZIP",
            f"Documentos_Processados.zip",
            "ZIP Files (*.zip)"
        )
        
        if file_path:
            try:
                from utils.file_generator import generate_zip
                
                # Mostrar loading
                self.progress_bar.setVisible(True)
                self.progress_bar.setFormat("Gerando ZIP... %p%")
                self.progress_bar.setValue(50)
                QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
                
                # Gerar ZIP
                zip_buffer = generate_zip(self.all_processed_data)
                
                # Salvar em disco
                with open(file_path, "wb") as f:
                    f.write(zip_buffer.getvalue())
                    
                QApplication.restoreOverrideCursor()
                self.progress_bar.setValue(100)
                QMessageBox.information(self, "Sucesso", "Arquivo ZIP salvo com sucesso!")
                self.progress_bar.setVisible(False)
                
            except Exception as e:
                QApplication.restoreOverrideCursor()
                self.progress_bar.setVisible(False)
                from PyQt6.QtWidgets import QMessageBox
                QMessageBox.critical(self, "Erro", f"Erro ao gerar ZIP: {str(e)}")

    def on_batch_finished(self, result):
        """Callback quando processamento completo termina"""
        import pandas as pd
        
        self.btn_select.setEnabled(True)
        self.progress_bar.setVisible(False)
        
        # Atualiza cache
        self.processed_cache = result['cache']
        
        # Combina todos os dados
        all_data = []
        for data_list in result['cache'].values():
            all_data.extend(data_list)
            
        self.all_processed_data = all_data # Salvar referência global
        
        if not all_data:
            self.add_log("⚠️ Nenhum documento encontrado")
            return
            
        # Habilitar botão de download
        if hasattr(self, 'btn_download_all'):
            self.btn_download_all.setEnabled(True)
        
        # Agrupar por funcionário
        df = pd.DataFrame(all_data)
        grouped = df.groupby('employee')

        # Atualizar título com contagem
        self.employees_group.setTitle(f"📋 Funcionários Encontrados ({len(grouped)} func, {len(all_data)} docs)")
        
        # Atualizar lista de funcionários
        self.employees_list.clear()
        for employee, group in grouped:
            self._add_employee_card(employee, group)
        
        self.add_log(f"✅ Total: {len(grouped)} funcionários, {len(all_data)} documentos")
    
    def _add_employee_card(self, employee, group):
        """Adiciona um card de funcionário na lista"""
        periods = sorted(group['period'].unique())
        month_range = f"{periods[0]} a {periods[-1]}" if len(periods) > 1 else periods[0]
        doc_count = len(group)
        
        # Criar widget
        widget = EmployeeWidget(employee, month_range, doc_count)
        widget.set_data(group)
        
        # Adicionar à lista
        item = QListWidgetItem(self.employees_list)
        item.setSizeHint(QSize(0, 72))
        self.employees_list.addItem(item)
        self.employees_list.setItemWidget(item, widget)
    
    def add_log(self, message):
        """Adiciona mensagem ao log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.append(f"[{timestamp}] {message}")
