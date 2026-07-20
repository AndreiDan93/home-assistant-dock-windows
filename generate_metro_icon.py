import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QImage, QPainter, QColor, QPen, QBrush, QPainterPath
from PyQt6.QtCore import Qt, QPointF

def create_metro_icon():
    app = QApplication(sys.argv)
    
    img = QImage(512, 512, QImage.Format.Format_ARGB32)
    img.fill(Qt.GlobalColor.transparent)
    
    painter = QPainter(img)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    
    metro_blue = QColor("#03A9F4")
    
    pen = QPen(metro_blue)
    pen.setWidth(45)
    pen.setJoinStyle(Qt.PenJoinStyle.MiterJoin)
    pen.setCapStyle(Qt.PenCapStyle.SquareCap)
    painter.setPen(pen)
    
    path = QPainterPath()
    path.moveTo(256, 70)
    path.lineTo(50, 260)
    path.moveTo(256, 70)
    path.lineTo(462, 260)
    
    path.moveTo(110, 206)
    path.lineTo(110, 440)
    path.lineTo(402, 440)
    path.lineTo(402, 206)
    
    painter.drawPath(path)
    
    pen_lines = QPen(metro_blue)
    pen_lines.setWidth(20)
    painter.setPen(pen_lines)
    
    center_y = 260
    painter.drawLine(QPointF(256, center_y), QPointF(160, 360))
    painter.drawLine(QPointF(256, center_y), QPointF(352, 360))
    
    painter.setPen(Qt.PenStyle.NoPen)
    
    yellow = QColor("#FFC107")
    green = QColor("#8BC34A")
    pink = QColor("#E91E63")
    
    painter.setBrush(QBrush(yellow))
    painter.drawEllipse(QPointF(256, center_y), 45, 45)
    
    painter.setBrush(QBrush(green))
    painter.drawEllipse(QPointF(160, 360), 40, 40)
    
    painter.setBrush(QBrush(pink))
    painter.drawEllipse(QPointF(352, 360), 40, 40)
    
    painter.end()
    
    img.save("app_icon.png")
    img.save("app_icon.ico")
    
    print("Icons generated successfully!")

if __name__ == "__main__":
    create_metro_icon()
