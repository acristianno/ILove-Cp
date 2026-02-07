"""
Utilitário para carregar ícones
"""
from PyQt6.QtGui import QIcon, QPixmap, QPainter, QColor
from PyQt6.QtCore import Qt


def create_heart_icon():
    """Cria ícone de coração vermelho programaticamente"""
    icon = QIcon()
    
    for size in [16, 32, 48, 64, 128, 256]:
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.GlobalColor.transparent)
        
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Desenha coração vermelho
        painter.setBrush(QColor("#D32F2F"))
        painter.setPen(Qt.PenStyle.NoPen)
        
        # Path simplificado do coração
        from PyQt6.QtGui import QPainterPath
        from PyQt6.QtCore import QPointF
        
        scale = size / 24.0  # Escala baseada no viewBox original
        
        path = QPainterPath()
        # Movido e simplificado do SVG original
        path.moveTo(12 * scale, 21 * scale)
        path.cubicTo(10.5 * scale, 19.5 * scale, 3 * scale, 14 * scale, 3 * scale, 9 * scale)
        path.cubicTo(3 * scale, 5 * scale, 6 * scale, 2 * scale, 9 * scale, 2 * scale)
        path.cubicTo(11 * scale, 2 * scale, 12 * scale, 3.5 * scale, 12 * scale, 3.5 * scale)
        path.cubicTo(12 * scale, 3.5 * scale, 13 * scale, 2 * scale, 15 * scale, 2 * scale)
        path.cubicTo(18 * scale, 2 * scale, 21 * scale, 5 * scale, 21 * scale, 9 * scale)
        path.cubicTo(21 * scale, 14 * scale, 13.5 * scale, 19.5 * scale, 12 * scale, 21 * scale)
        
        painter.drawPath(path)
        painter.end()
        
        icon.addPixmap(pixmap)
    
    return icon



def save_icon_as_png(svg_path, output_path, size=256):
    """Salva SVG como PNG"""
    pixmap = svg_to_pixmap(svg_path, size)
    pixmap.save(output_path, "PNG")
