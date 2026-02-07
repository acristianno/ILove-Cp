"""
Estilos Modernos 2026 - Zero Bibliotecas Extras
Design inspirado em Figma, Linear, Notion
"""

class AppStyles:
    """Estilos modernos com glassmorphism e depth"""
    
    # Cores Frimesa (Atualizadas)
    PRIMARY_RED = "#D32F2F"
    PRIMARY_RED_DARK = "#B71C1C"
    PRIMARY_RED_LIGHT = "#EF5350"
    PRIMARY_RED_ALPHA = "rgba(211, 47, 47, 0.1)"
    
    ACCENT_BLUE = "#2196F3"
    ACCENT_BLUE_DARK = "#1976D2"
    
    # Cores modernas 2026
    BACKGROUND = "#F5F7FA"  # Mais suave que branco
    SURFACE = "#FFFFFF"
    SURFACE_ELEVATED = "#FFFFFF"
    BORDER = "#E0E4E8"
    BORDER_HOVER = "#D32F2F"
    
    TEXT_PRIMARY = "#1A202C"
    TEXT_SECONDARY = "#718096"
    TEXT_TERTIARY = "#A0AEC0"
    
    # Sombras (depth)
    SHADOW_SM = "0 1px 3px rgba(0,0,0,0.08)"
    SHADOW_MD = "0 4px 6px rgba(0,0,0,0.07), 0 2px 4px rgba(0,0,0,0.06)"
    SHADOW_LG = "0 10px 15px rgba(0,0,0,0.08), 0 4px 6px rgba(0,0,0,0.05)"
    SHADOW_HOVER = "0 20px 25px rgba(0,0,0,0.1), 0 10px 10px rgba(0,0,0,0.04)"
    
    # Logs (tema escuro moderno)
    LOG_BG = "#1E1E2E"
    LOG_TEXT = "#CDD6F4"
    
    # Fontes
    FONT_FAMILY = "Segoe UI"
    
    @staticmethod
    def get_main_window():
        """Estilo global moderno"""
        return f"""
            QMainWindow {{
                background-color: {AppStyles.BACKGROUND};
            }}
            
            QGroupBox {{
                font-weight: 600;
                font-size: 13px;
                color: {AppStyles.TEXT_PRIMARY};
                border: none;
                background-color: transparent;
                margin-top: 20px;
                padding-top: 12px;
            }}
            
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 8px;
                color: {AppStyles.TEXT_SECONDARY};
            }}
        """
    
    @staticmethod
    def get_button_primary():
        """Botão principal moderno com gradiente"""
        return f"""
            QPushButton {{
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 {AppStyles.PRIMARY_RED_LIGHT},
                    stop:1 {AppStyles.PRIMARY_RED}
                );
                color: white;
                border: none;
                border-radius: 12px;
                padding: 14px 32px;
                font-weight: 600;
                font-size: 14px;
                letter-spacing: 0.3px;
            }}
            
            QPushButton:hover {{
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 {AppStyles.PRIMARY_RED},
                    stop:1 {AppStyles.PRIMARY_RED_DARK}
                );
                padding: 15px 33px;
            }}
            
            QPushButton:pressed {{
                background: {AppStyles.PRIMARY_RED_DARK};
                padding: 14px 32px;
            }}
        """

    @staticmethod
    def get_button_success():
        """Botão verde para downloads"""
        return f"""
            QPushButton {{
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 #66BB6A,
                    stop:1 #43A047
                );
                color: white;
                border: none;
                border-radius: 12px;
                padding: 14px 32px;
                font-weight: 600;
                font-size: 14px;
                letter-spacing: 0.3px;
            }}
            
            QPushButton:hover {{
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 #43A047,
                    stop:1 #2E7D32
                );
                padding: 15px 33px;
            }}
            
            QPushButton:pressed {{
                background: #2E7D32;
                padding: 14px 32px;
            }}
        """

    @staticmethod
    def get_button_secondary():
        """Botão secundário (azul)"""
        return f"""
            QPushButton {{
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 {AppStyles.ACCENT_BLUE},
                    stop:1 {AppStyles.ACCENT_BLUE_DARK}
                );
                color: white;
                border: none;
                border-radius: 12px;
                padding: 14px 32px;
                font-weight: 600;
                font-size: 14px;
                letter-spacing: 0.3px;
            }}
            
            QPushButton:hover {{
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 {AppStyles.ACCENT_BLUE_DARK},
                    stop:1 #0D47A1
                );
                padding: 15px 33px;
            }}
            
            QPushButton:pressed {{
                background: #0D47A1;
                padding: 14px 32px;
            }}
        """
    
    @staticmethod
    def get_button_action(color, hover_color):
        """Botões de ação com sombra"""
        return f"""
            QPushButton {{
                background-color: {color};
                color: white;
                border: none;
                border-radius: 8px;
                font-weight: 600;
                font-size: 13px;
                padding: 2px;
            }}
            
            QPushButton:hover {{
                background-color: {hover_color};
            }}
        """
    
    @staticmethod
    def get_progress_bar():
        """Barra de progresso moderna"""
        return f"""
            QProgressBar {{
                border: none;
                border-radius: 8px;
                background-color: {AppStyles.BORDER};
                text-align: center;
                height: 8px;
                font-size: 12px;
                font-weight: 600;
                color: {AppStyles.TEXT_SECONDARY};
            }}
            
            QProgressBar::chunk {{
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 {AppStyles.PRIMARY_RED_LIGHT},
                    stop:1 {AppStyles.PRIMARY_RED}
                );
                border-radius: 8px;
            }}
        """
    
    @staticmethod
    def get_list_widget():
        """Lista moderna com glassmorphism"""
        return f"""
            QListWidget {{
                border: 1px solid {AppStyles.BORDER};
                border-radius: 16px;
                background-color: {AppStyles.SURFACE};
                padding: 8px;
                outline: none;
            }}
            
            QListWidget::item {{
                padding: 0px;
                margin: 0px;
                border: none;
                background: transparent;
            }}
            
            QListWidget::item:hover {{
                background: transparent;
            }}
        """
    
    @staticmethod
    def get_log_text():
        """Terminal moderno"""
        return f"""
            QTextEdit {{
                border: 1px solid {AppStyles.BORDER};
                border-radius: 12px;
                background-color: {AppStyles.LOG_BG};
                color: {AppStyles.LOG_TEXT};
                font-family: 'Cascadia Code', 'Fira Code', 'Consolas', monospace;
                font-size: 12px;
                padding: 12px;
                selection-background-color: rgba(100, 108, 255, 0.3);
            }}
        """
    
    @staticmethod
    def get_employee_card():
        """Card de funcionário - Glassmorphism moderno"""
        return f"""
            EmployeeWidget {{
                background-color: {AppStyles.SURFACE};
                border: 1px solid {AppStyles.BORDER};
                border-radius: 14px;
                padding: 4px;
            }}
            
            EmployeeWidget:hover {{
                border: 2px solid {AppStyles.PRIMARY_RED};
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(255, 255, 255, 1),
                    stop:1 rgba(255, 245, 245, 1)
                );
            }}
        """
    
    @staticmethod
    def get_header_title():
        """Estilo para título principal"""
        return f"""
            color: {AppStyles.PRIMARY_RED};
            font-weight: 700;
            letter-spacing: -0.5px;
        """
    
    @staticmethod
    def get_header_subtitle():
        """Estilo para subtítulo"""
        return f"""
            color: {AppStyles.TEXT_SECONDARY};
            font-weight: 400;
            letter-spacing: 0.2px;
        """
