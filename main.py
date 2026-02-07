"""
Cartão Ponto Organizer - Desktop App
Entry Point

Arquitetura modular enterprise-grade:
- ui/ - Componentes de interface
- utils/ - Processamento e lógica
"""

import sys
from PyQt6.QtWidgets import QApplication
from ui import MainWindow


def main():
    """Entry point da aplicação"""
    # Necessário para multiprocessing no Windows (PyInstaller)
    import multiprocessing
    multiprocessing.freeze_support()
    
    app = QApplication(sys.argv)
    app.setStyle('Fusion')  # Estilo moderno
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
