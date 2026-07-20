import sys
import os
import json
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QMenu, QInputDialog, QToolButton, QFrame)
from PyQt6.QtCore import Qt, QTimer, QSize, QPropertyAnimation, QMimeData, QPoint, QEasingCurve
from PyQt6.QtGui import QIcon, QAction, QColor, QPainter, QBrush, QDrag, QRegion

class HAButton(QToolButton):
    """
    Buton personalizat care reprezintă o entitate Home Assistant.
    """
    def __init__(self, entity, ha_client, config, parent=None):
        super().__init__(parent)
        self.entity_id = entity['entity_id']
        self.display_type = entity.get('display_type', 'toggle')
        self.custom_name = entity.get('custom_name')
        self.entity_color = entity.get('on_color')
        
        domain = self.entity_id.split('.')[0].lower()
        if domain in ['sensor', 'binary_sensor']:
            self.display_type = 'state'
            
        self.ha_client = ha_client
        self.config = config
        self.preview_color = None
        self.icon_path = entity.get('icon', '')
        
        app_dir = os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) else os.path.dirname(os.path.abspath(__file__))
        meipass_dir = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
        
        abs_icon_path = ''
        if self.icon_path:
            user_icon = os.path.join(app_dir, self.icon_path)
            if os.path.exists(user_icon):
                abs_icon_path = user_icon
            else:
                abs_icon_path = os.path.join(meipass_dir, self.icon_path)
        
        if not abs_icon_path or not os.path.exists(abs_icon_path):
            name_check = (self.custom_name or self.entity_id).lower()
            domain = self.entity_id.split('.')[0].lower()
            
            if domain == 'climate' or 'ac' in name_check or 'aer' in name_check:
                if 'termostat' in name_check or 'thermostat' in name_check:
                    self.icon_path = "icons/thermostat.svg"
                else:
                    self.icon_path = "icons/ac.svg"
            elif domain == 'alarm_control_panel' or 'alarm' in name_check:
                self.icon_path = "icons/alarm.svg"
            elif domain == 'cover' or 'jaluzele' in name_check or 'blinds' in name_check or 'shutter' in name_check:
                self.icon_path = "icons/blinds.svg"
            elif 'garage' in name_check or 'garaj' in name_check:
                self.icon_path = "icons/garage.svg"
            elif domain == 'vacuum' or 'aspirator' in name_check or 'vacuum' in name_check:
                self.icon_path = "icons/vacuum.svg"
            elif domain == 'lock' or 'lock' in name_check or 'incuietoare' in name_check:
                self.icon_path = "icons/lock.svg"
            elif domain == 'fan' or 'fan' in name_check or 'ventilator' in name_check:
                self.icon_path = "icons/fan.svg"
            elif domain == 'camera' or 'camera' in name_check or 'cctv' in name_check:
                self.icon_path = "icons/camera.svg"
            elif domain == 'media_player' and ('boxa' in name_check or 'speaker' in name_check):
                self.icon_path = "icons/speaker.svg"
            elif domain == 'media_player' or 'tv' in name_check or 'televizor' in name_check:
                self.icon_path = "icons/tv.svg"
            elif 'miscare' in name_check or 'motion' in name_check:
                self.icon_path = "icons/motion.svg"
            elif 'usa' in name_check or 'fereastra' in name_check or 'door' in name_check or 'window' in name_check:
                self.icon_path = "icons/door_sensor.svg"
            elif 'pc' in name_check or 'computer' in name_check or 'calculator' in name_check:
                self.icon_path = "icons/pc.svg"
            elif 'plug' in name_check or 'socket' in name_check or 'priza' in name_check:
                self.icon_path = "icons/plug.svg"
            elif domain == 'light' or 'bec' in name_check or 'lampa' in name_check:
                self.icon_path = "icons/light.svg"
            else:
                self.icon_path = "icons/switch.svg"
            user_icon = os.path.join(app_dir, self.icon_path)
            abs_icon_path = user_icon if os.path.exists(user_icon) else os.path.join(meipass_dir, self.icon_path)
                
        self.state = "off"
        
        self.setFixedSize(QSize(70, 70))
        self.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        
        if self.display_type == 'toggle':
            self.setCursor(Qt.CursorShape.PointingHandCursor)
            self.clicked.connect(self.on_click)
            
            if self.custom_name:
                self.setText(self.custom_name)
            elif not os.path.exists(abs_icon_path):
                self.setText(self.entity_id.split('.')[1][:4].capitalize())
            else:
                # Folosim un Non-Breaking Space pentru a forța butonul să rezerve spațiu pentru text
                self.setText("\u00A0") 
                
            self.update_style()
        else:
            self.setCursor(Qt.CursorShape.ArrowCursor)
            self.setStyleSheet(self.get_display_style())
            self.setText("...")

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_start_pos = event.pos()
        super().mousePressEvent(event)
        
    def mouseMoveEvent(self, event):
        if not self.config.get('locked', False):
            if event.buttons() & Qt.MouseButton.LeftButton:
                if hasattr(self, 'drag_start_pos'):
                    if (event.pos() - self.drag_start_pos).manhattanLength() > QApplication.startDragDistance():
                        drag = QDrag(self)
                        mime = QMimeData()
                        mime.setText(self.entity_id)
                        drag.setMimeData(mime)
                        
                        pixmap = self.grab()
                        drag.setPixmap(pixmap)
                        drag.setHotSpot(event.pos())
                        
                        drag.exec(Qt.DropAction.MoveAction)
                        return
        super().mouseMoveEvent(event)

    def on_click(self):
        if self.display_type != 'toggle':
            return
            
        self.ha_client.toggle_entity(self.entity_id)
        self.state = "on" if self.state == "off" else "off"
        self.update_style()
        QTimer.singleShot(1000, self.update_state_from_ha)

    def update_state_with_data(self, state_data):
        if not state_data:
            return
            
        if self.display_type == 'toggle':
            new_state = state_data.get('state', 'off')
            if new_state != self.state:
                self.state = new_state
                self.update_style()
        elif self.display_type == 'state':
            val = state_data.get('state', '')
            unit = state_data.get('attributes', {}).get('unit_of_measurement', '')
            
            # Format display
            if val.replace('.', '', 1).isdigit():
                try:
                    val = str(round(float(val), 1))
                except ValueError:
                    pass
                    
            if self.custom_name:
                self.setText(f"{self.custom_name}\n{val} {unit}".strip())
            else:
                self.setText(f"{val} {unit}".strip())
                
        elif self.display_type.startswith('attribute:'):
            attr = self.display_type.split(':', 1)[1]
            val = state_data.get('attributes', {}).get(attr, 'N/A')
            prefix = f"{self.custom_name}: \n" if self.custom_name else ""
            self.setText(f"{prefix}{val}")

    def update_state_from_ha(self):
        state_data = self.ha_client.get_state(self.entity_id)
        self.update_state_with_data(state_data)

    def get_display_style(self):
        return """
            QToolButton {
                background-color: rgba(40, 40, 60, 200);
                border: 2px solid #888;
                border-radius: 12px;
                color: #1affff;
                font-weight: bold;
                font-size: 14px;
            }
        """

    def update_style(self):
        if self.display_type != 'toggle':
            return
            
        # O mărime constantă și echilibrată a iconiței asigură centrarea perfectă pe verticală
        # Iconiță de 32px + Text (aprox 15px) = 47px, încadrându-se perfect în butonul de 70x70
        icon_size = QSize(32, 32)
        
        # 1. Preview color (for Properties dialog preview)
        # 2. Entity-specific custom color
        # 3. Global default color
        on_color_hex = getattr(self, 'preview_color', None)
        if not on_color_hex:
            on_color_hex = self.entity_color
        if not on_color_hex:
            on_color_hex = self.config.get('on_color', '#FFD700')
            
        c = QColor(on_color_hex)
        bg_rgba = f"rgba({c.red()}, {c.green()}, {c.blue()}, 220)"
        hover_rgba = f"rgba({c.red()}, {c.green()}, {c.blue()}, 255)"
            
        app_dir = os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) else os.path.dirname(os.path.abspath(__file__))
        meipass_dir = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
        
        abs_icon_path = ''
        if self.icon_path:
            user_icon = os.path.join(app_dir, self.icon_path)
            if os.path.exists(user_icon):
                abs_icon_path = user_icon
            else:
                abs_icon_path = os.path.join(meipass_dir, self.icon_path)
        
        base_icon = abs_icon_path.replace('.png', '') if abs_icon_path.endswith('.png') else abs_icon_path
        icon_on = f"{base_icon}_on.png"
        icon_off = f"{base_icon}_off.png"

        # Stări care sunt considerate "pornite" sau "active"
        is_on = self.state.lower() not in ["off", "unavailable", "unknown", "idle", "standby", "paused", "closed", "locked"]

        if is_on:
            if os.path.exists(icon_on):
                self.setIcon(QIcon(icon_on))
                self.setIconSize(icon_size)
            elif os.path.exists(abs_icon_path):
                self.setIcon(QIcon(abs_icon_path))
                self.setIconSize(icon_size)
            
            self.setStyleSheet(f"""
                QToolButton {{
                    background-color: {bg_rgba};
                    color: #fff;
                    border: 2px solid {on_color_hex};
                    border-radius: 10px;
                    font-weight: bold;
                    padding: 2px;
                }}
                QToolButton:hover {{
                    background-color: {hover_rgba};
                }}
            """)
        else:
            if os.path.exists(icon_off):
                self.setIcon(QIcon(icon_off))
                self.setIconSize(icon_size)
            elif os.path.exists(abs_icon_path):
                self.setIcon(QIcon(abs_icon_path))
                self.setIconSize(icon_size)
                
            self.setStyleSheet("""
                QToolButton {
                    background-color: rgba(60, 60, 60, 200); /* Gri închis semi-transparent */
                    border: 2px solid #888;
                    border-radius: 12px;
                    color: white;
                    font-weight: bold;
                    font-size: 10px;
                    padding: 2px;
                }
                QToolButton:hover {
                    background-color: rgba(80, 80, 80, 255);
                }
            """)

class DockWindow(QWidget):
    """
    Fereastra principală (Dock) transparentă, frameless, always-on-top.
    """
    def __init__(self, config, config_path, ha_client):
        super().__init__()
        self.config = config
        self.config_path = config_path
        self.ha_client = ha_client
        
        self.locked = self.config.get('locked', False)
        self.setAcceptDrops(True)
        self.drag_position = None
        
        app_icon_path = os.path.join(getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__))), 'app_icon.png')
        if os.path.exists(app_icon_path):
            self.setWindowIcon(QIcon(app_icon_path))
            
        self.init_ui()
        
        self.poll_timer = QTimer(self)
        self.poll_timer.timeout.connect(self.poll_states)
        
        self.preview_opacity = None
        
        # Auto-hide setup
        self.auto_hide_timer = QTimer(self)
        self.auto_hide_timer.setSingleShot(True)
        self.auto_hide_timer.timeout.connect(self.hide_dock)
        self.animation = QPropertyAnimation(self, b"pos")
        self.animation.setEasingCurve(QEasingCurve.Type.InOutQuad)
        self.animation.setDuration(250)
        self.is_hidden = False
        
        self.poll_timer.start(5000)
        self.layout.addStretch()
        
        QTimer.singleShot(0, self.poll_states)

    def set_preview_opacity(self, opacity):
        self.preview_opacity = opacity
        self.update()
        
    def set_preview_color(self, hex_color):
        for btn in self.buttons:
            btn.preview_color = hex_color
            btn.update_style()
            
    def clear_preview(self):
        self.preview_opacity = None
        for btn in self.buttons:
            btn.preview_color = None
            btn.update_style()
        self.update()

    def init_ui(self):
        flags = Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool
        if self.config.get('overlay', True):
            flags |= Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.WindowDoesNotAcceptFocus
            
        self.setWindowFlags(flags)
        if self.config.get('overlay', True):
            self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        
        # Fundal translucid (permite ca paintEvent să deseneze cu transparență alpha)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        dock_pos = self.config.get('dock_position', 'Right').lower()
        if dock_pos in ['top', 'bottom']:
            self.layout = QHBoxLayout()
        else:
            self.layout = QVBoxLayout()
            
        self.layout.setContentsMargins(15, 15, 15, 15)
        self.layout.setSpacing(10)
        
        self.buttons = []
        self.separators = []
        
        is_horizontal = dock_pos in ['top', 'bottom']
        
        for entity in self.config.get('entities', []):
            btn = HAButton(entity, self.ha_client, self.config)
            self.layout.addWidget(btn)
            self.buttons.append(btn)
            
            if entity.get('separator'):
                line = QFrame()
                if is_horizontal:
                    line.setFrameShape(QFrame.Shape.VLine)
                    line.setFixedWidth(2)
                else:
                    line.setFrameShape(QFrame.Shape.HLine)
                    line.setFixedHeight(2)
                line.setStyleSheet("background-color: #555; border: none;")
                self.layout.addWidget(line)
                self.separators.append(line)
            
        self.setLayout(self.layout)
        
        # Restaurare poziție salvată
        pos = self.config.get('position')
        if pos:
            from PyQt6.QtCore import QPoint
            x, y = pos['x'], pos['y']
            target_screen = QApplication.primaryScreen()
            saved_point = QPoint(x, y)
            for screen in QApplication.screens():
                if screen.geometry().contains(saved_point):
                    target_screen = screen
                    break
                    
            screen_geom = target_screen.geometry()
            dock_pos = self.config.get('dock_position', 'Right').lower()
            self.adjustSize()
            
            if dock_pos == 'left':
                x = screen_geom.x()
            elif dock_pos == 'right':
                x = screen_geom.x() + screen_geom.width() - self.width()
            elif dock_pos == 'top':
                y = screen_geom.y()
            elif dock_pos == 'bottom':
                y = screen_geom.y() + screen_geom.height() - self.height()
                
            self.move(x, y)
        else:
            QTimer.singleShot(10, self.snap_to_edge_center)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        op = self.preview_opacity if self.preview_opacity is not None else self.config.get('bg_opacity', 0.8)
        
        # Desenăm fundalul dock-ului cu opacitate
        brush = QBrush(QColor(0, 0, 0, int(255 * op)))
        painter.setBrush(brush)
        painter.setPen(Qt.PenStyle.NoPen)
        
        from PyQt6.QtGui import QPainterPath
        path = QPainterPath()
        path.setFillRule(Qt.FillRule.WindingFill)
        
        rect = self.rect()
        dock_pos = self.config.get('dock_position', 'Right').lower()
        r = 15.0
        
        x = float(rect.x())
        y = float(rect.y())
        w = float(rect.width())
        h = float(rect.height())
        
        path.addRoundedRect(x, y, w, h, r, r)
        
        # Adăugăm dreptunghiuri simple peste colțurile care trebuie să fie ascuțite (drepte)
        if dock_pos == 'left':
            path.addRect(x, y, r, r) # top-left
            path.addRect(x, h - r, r, r) # bottom-left
        elif dock_pos == 'right':
            path.addRect(w - r, y, r, r) # top-right
            path.addRect(w - r, h - r, r, r) # bottom-right
        elif dock_pos == 'top':
            path.addRect(x, y, r, r) # top-left
            path.addRect(w - r, y, r, r) # top-right
        elif dock_pos == 'bottom':
            path.addRect(x, h - r, r, r) # bottom-left
            path.addRect(w - r, h - r, r, r) # bottom-right
            
        painter.drawPath(path)

    def poll_states(self):
        """Actualizează stările tuturor butoanelor."""
        all_states = self.ha_client.get_all_entities()
        if all_states:
            state_dict = {item['entity_id']: item for item in all_states}
            for btn in self.buttons:
                if btn.entity_id in state_dict:
                    btn.update_state_with_data(state_dict[btn.entity_id])
        else:
            for btn in self.buttons:
                btn.update_state_from_ha()

    # --- Reordonare Drag & Drop ---
    def dragEnterEvent(self, event):
        if event.mimeData().hasText() and not self.config.get('locked', False):
            event.acceptProposedAction()
            
    def dropEvent(self, event):
        if event.mimeData().hasText() and not self.config.get('locked', False):
            source_id = event.mimeData().text()
            
            drop_pos = event.position().toPoint()
            target_widget = self.childAt(drop_pos)
            
            target_id = None
            while target_widget:
                if isinstance(target_widget, HAButton):
                    target_id = target_widget.entity_id
                    break
                target_widget = target_widget.parentWidget()
                
            if target_id and target_id != source_id:
                entities = self.config.get('entities', [])
                source_idx = next((i for i, e in enumerate(entities) if e['entity_id'] == source_id), -1)
                target_idx = next((i for i, e in enumerate(entities) if e['entity_id'] == target_id), -1)
                
                if source_idx != -1 and target_idx != -1:
                    item = entities.pop(source_idx)
                    entities.insert(target_idx, item)
                    self.save_config()
                    QTimer.singleShot(0, self.rebuild_layout)
                    
            event.acceptProposedAction()
            
    def rebuild_layout(self):
        for btn in self.buttons:
            self.layout.removeWidget(btn)
            btn.deleteLater()
            
        for sep in getattr(self, 'separators', []):
            self.layout.removeWidget(sep)
            sep.deleteLater()
            
        self.buttons = []
        self.separators = []
        
        dock_pos = self.config.get('dock_position', 'Right').lower()
        is_horizontal = dock_pos in ['top', 'bottom']
        
        for entity in self.config.get('entities', []):
            btn = HAButton(entity, self.ha_client, self.config)
            self.layout.addWidget(btn)
            self.buttons.append(btn)
            
            if entity.get('separator'):
                line = QFrame()
                if is_horizontal:
                    line.setFrameShape(QFrame.Shape.VLine)
                    line.setFixedWidth(2)
                else:
                    line.setFrameShape(QFrame.Shape.HLine)
                    line.setFixedHeight(2)
                line.setStyleSheet("background-color: #555; border: none;")
                self.layout.addWidget(line)
                self.separators.append(line)
            
    # --- Funcții pentru mutarea ferestrei (Drag and Drop fundal) ---
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and not self.config.get('locked', False):
            self.drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton and self.drag_position is not None and not self.config.get('locked', False):
            dock_pos = self.config.get('dock_position', 'Right').lower()
            new_pos = event.globalPosition().toPoint() - self.drag_position
            if dock_pos in ['left', 'right']:
                self.move(self.x(), new_pos.y())
            elif dock_pos in ['top', 'bottom']:
                self.move(new_pos.x(), self.y())
            else:
                self.move(new_pos)
            self.visible_pos = self.pos()
            self.hide_screen_geom = self.screen().geometry()
            event.accept()

    def moveEvent(self, event):
        super().moveEvent(event)
        self.update_mask_for_screen()

    def update_mask_for_screen(self):
        if not self.config.get('auto_hide', False):
            self.clearMask()
            return
            
        screen_geom = getattr(self, 'hide_screen_geom', None)
        if not screen_geom:
            self.clearMask()
            return
            
        from PyQt6.QtCore import QRect
        window_rect = QRect(self.pos(), self.size())
        intersected = window_rect.intersected(screen_geom)
        
        if intersected.isEmpty():
            return
            
        local_rect = QRect(
            intersected.x() - self.x(),
            intersected.y() - self.y(),
            intersected.width(),
            intersected.height()
        )
        if local_rect == self.rect():
            self.clearMask()
        else:
            self.setMask(QRegion(local_rect))

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_position = None
            self.save_config()
            event.accept()

    # --- Meniu Contextual (Right Click) ---
    def contextMenuEvent(self, event):
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background-color: #2b2b2b;
                color: #e0e0e0;
                border: 1px solid #555;
            }
            QMenu::item {
                padding: 5px 20px 5px 20px;
            }
            QMenu::item:selected {
                background-color: #0078d7;
                color: white;
            }
        """)
        
        lock_action = QAction("Deblochează poziția" if self.locked else "Blochează poziția", self)
        lock_action.triggered.connect(self.toggle_lock)
        menu.addAction(lock_action)
        
        opacity_action = QAction("Schimbă opacitate", self)
        opacity_action.triggered.connect(self.change_opacity)
        menu.addAction(opacity_action)
        
        menu.addSeparator()
        
        close_action = QAction("Închide aplicația", self)
        close_action.triggered.connect(self.close_app)
        menu.addAction(close_action)
        
        menu.exec(event.globalPosition().toPoint())

    def toggle_lock(self):
        self.locked = not self.locked
        self.save_config()

    def change_opacity(self):
        # Dialog pentru introducerea unei valori între 0.0 și 1.0
        current_op = self.config.get('bg_opacity', 0.8)
        value, ok = QInputDialog.getDouble(
            self, "Opacitate Fundal", 
            "Introduceți valoarea (0.0 - 1.0):", 
            current_op, 0.0, 1.0, 2
        )
        if ok:
            self.config['bg_opacity'] = value
            self.repaint() # Forțăm redesenarea fundalului
            self.save_config()

    def save_config(self):
        """Salvează starea curentă (poziție) în fișier."""
        if self.is_hidden and hasattr(self, 'visible_pos'):
            self.config['position'] = {'x': self.visible_pos.x(), 'y': self.visible_pos.y()}
        else:
            self.config['position'] = {'x': self.x(), 'y': self.y()}
        self.config['locked'] = self.locked
        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4)
        except Exception as e:
            print(f"Eroare la salvarea configurației: {e}")

    def close_app(self):
        self.save_config()
        QApplication.quit()
        
    def snap_to_edge_center(self):
        screen_geom = self.screen().geometry()
        dock_pos = self.config.get('dock_position', 'Right').lower()
        
        self.adjustSize()
        
        target_x, target_y = 0, 0
        
        if dock_pos == 'left':
            target_x = screen_geom.x()
            target_y = screen_geom.y() + (screen_geom.height() - self.height()) // 2
        elif dock_pos == 'right':
            target_x = screen_geom.x() + screen_geom.width() - self.width()
            target_y = screen_geom.y() + (screen_geom.height() - self.height()) // 2
        elif dock_pos == 'top':
            target_x = screen_geom.x() + (screen_geom.width() - self.width()) // 2
            target_y = screen_geom.y()
        elif dock_pos == 'bottom':
            target_x = screen_geom.x() + (screen_geom.width() - self.width()) // 2
            target_y = screen_geom.y() + screen_geom.height() - self.height()
            
        self.move(target_x, target_y)
        self.save_config()
        
    def showEvent(self, event):
        super().showEvent(event)
        if self.config.get('auto_hide', False):
            QTimer.singleShot(1000, self.initial_hide_check)

    def initial_hide_check(self):
        if not self.underMouse():
            self.hide_dock()

    def closeEvent(self, event):
        super().closeEvent(event)

    def enterEvent(self, event):
        if self.config.get('auto_hide', False):
            self.auto_hide_timer.stop()
            self.show_dock_animation()
        super().enterEvent(event)

    def leaveEvent(self, event):
        if self.config.get('auto_hide', False):
            self.auto_hide_timer.start(500)
        super().leaveEvent(event)

    def hide_dock(self):
        if not self.config.get('auto_hide', False) or self.is_hidden:
            return
        
        self.visible_pos = self.pos()
        self.hide_screen_geom = self.screen().geometry()
        target_pos = self.pos()
        visible_pixels = 5
        dock_pos = self.config.get('dock_position', 'Right').lower()
        screen_geom = self.screen().geometry()
        
        if dock_pos == 'left':
            target_pos.setX(screen_geom.x() - self.width() + visible_pixels)
        elif dock_pos == 'right':
            target_pos.setX(screen_geom.x() + screen_geom.width() - visible_pixels)
        elif dock_pos == 'top':
            target_pos.setY(screen_geom.y() - self.height() + visible_pixels)
        elif dock_pos == 'bottom':
            target_pos.setY(screen_geom.y() + screen_geom.height() - visible_pixels)
            
        self.animation.setStartValue(self.pos())
        self.animation.setEndValue(target_pos)
        self.animation.start()
        self.is_hidden = True

    def show_dock_animation(self):
        if not self.is_hidden:
            return
            
        target_pos = getattr(self, 'visible_pos', self.pos())
        self.hide_screen_geom = self.screen().geometry()
        
        self.animation.setStartValue(self.pos())
        self.animation.setEndValue(target_pos)
        self.animation.start()
        self.is_hidden = False
