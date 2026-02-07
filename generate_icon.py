from utils.icon_utils import create_heart_icon
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QIcon
import os
import sys

app = QApplication(sys.argv)

if not os.path.exists('assets'):
    os.makedirs('assets')

icon = create_heart_icon()
pixmap = icon.pixmap(256, 256)
success = pixmap.save("assets/heart_icon.ico", "ICO")

if success:
    print("Icon saved successfully to assets/heart_icon.ico")
else:
    print("Failed to save icon")
