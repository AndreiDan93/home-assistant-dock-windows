import json
import os
import sys
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QTreeWidget, 
                             QTreeWidgetItem, QPushButton, QLabel, QMessageBox,
                             QWidget, QCheckBox, QListWidget, QStackedWidget,
                             QSlider, QColorDialog, QFrame, QFileDialog, QComboBox, QLineEdit)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor, QIcon

class PropertiesDialog(QDialog):
    config_saved = pyqtSignal()

    def __init__(self, config, config_path, ha_client, dock_window=None, parent=None):
        super().__init__(parent)
        self.config = config
        self.config_path = config_path
        self.ha_client = ha_client
        self.dock_window = dock_window
        self.entity_icons = {}
        self.custom_names = {}
        self.custom_colors = {}
        self.entity_separators = {}
        self.ha_names = {}

        
        self.setWindowTitle("Dock Settings")
        self.setMinimumSize(600, 500)
        
        app_icon_path = os.path.join(getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__))), 'app_icon.png')
        if os.path.exists(app_icon_path):
            self.setWindowIcon(QIcon(app_icon_path))
        
        self.init_ui()
        self.load_entities()

    def init_ui(self):
        main_layout = QVBoxLayout()
        
        # --- Sidebar and Content ---
        content_layout = QHBoxLayout()
        
        self.sidebar = QListWidget()
        self.sidebar.setFixedWidth(120)
        self.sidebar.addItem("General")
        self.sidebar.addItem("Entities")
        self.sidebar.addItem("Customize")
        self.sidebar.currentRowChanged.connect(self.change_page)
        
        # Remove hardcoded colors to respect native dark/light themes
        self.sidebar.setStyleSheet("""
            QListWidget {
                border-right: 1px solid #ccc;
                font-size: 13px;
                background: transparent;
            }
            QListWidget::item {
                padding: 6px;
                border-radius: 4px;
            }
        """)
        
        content_layout.addWidget(self.sidebar)
        
        self.stacked_widget = QStackedWidget()
        
        # --- Page 0: General ---
        self.page_general = QWidget()
        general_layout = QVBoxLayout()
        
        self.info_label = QLabel("<h2>General Settings</h2>")
        general_layout.addWidget(self.info_label)
        
        url_layout = QHBoxLayout()
        url_layout.addWidget(QLabel("HA URL:"))
        self.url_edit = QLineEdit()
        self.url_edit.setText(self.config.get('ha_url', 'http://homeassistant.local:8123'))
        url_layout.addWidget(self.url_edit)
        general_layout.addLayout(url_layout)
        
        token_layout = QVBoxLayout()
        token_layout.addWidget(QLabel("API Key (Long-Lived Access Token):"))
        self.token_edit = QLineEdit()
        self.token_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.token_edit.setText(self.config.get('ha_token', ''))
        token_layout.addWidget(self.token_edit)
        general_layout.addLayout(token_layout)
        
        self.start_with_windows_cb = QCheckBox("Start with Windows")
        self.overlay_cb = QCheckBox("Always on Top (Overlay)")
        self.locked_cb = QCheckBox("Lock Position (Disable dragging)")
        
        self.overlay_cb.setChecked(self.config.get('overlay', True))
        self.locked_cb.setChecked(self.config.get('locked', False))
        self.start_with_windows_cb.setChecked(self.check_startup_registry())
        
        general_layout.addWidget(self.start_with_windows_cb)
        general_layout.addWidget(self.overlay_cb)
        general_layout.addWidget(self.locked_cb)
        
        pos_layout = QHBoxLayout()
        pos_layout.addWidget(QLabel("Dock Position:"))
        self.position_combo = QComboBox()
        self.position_combo.addItems(["Top", "Bottom", "Left", "Right"])
        current_pos = self.config.get('dock_position', 'Right')
        self.position_combo.setCurrentText(current_pos.capitalize())
        pos_layout.addWidget(self.position_combo)
        pos_layout.addStretch()
        general_layout.addLayout(pos_layout)

        self.auto_hide_cb = QCheckBox("Auto-hide")
        self.auto_hide_cb.setChecked(self.config.get('auto_hide', False))
        general_layout.addWidget(self.auto_hide_cb)

        general_layout.addStretch()
        
        self.page_general.setLayout(general_layout)
        self.stacked_widget.addWidget(self.page_general)
        
        # --- Page 1: Entities ---
        self.page_entities = QWidget()
        entities_layout = QVBoxLayout()
        
        entities_title = QLabel("<h2>Entities</h2>")
        entities_layout.addWidget(entities_title)
        
        self.info_label = QLabel("Select the functions you want to display (maximum 10).\nDouble-click an item name to rename it.")
        entities_layout.addWidget(self.info_label)
        
        self.entities_tree = QTreeWidget()
        self.entities_tree.setHeaderLabels(["Name", "Entity ID"])
        self.entities_tree.setColumnWidth(0, 200)
        
        entities_layout.addWidget(self.entities_tree)
        self.page_entities.setLayout(entities_layout)
        self.stacked_widget.addWidget(self.page_entities)
        
        # --- Page 2: Customize ---
        self.page_customize = QWidget()
        customize_layout = QVBoxLayout()
        
        customize_title = QLabel("<h2>Customize Apperance</h2>")
        customize_layout.addWidget(customize_title)
        
        # Opacity Slider
        opacity_layout = QHBoxLayout()
        self.opacity_label = QLabel("Background Opacity:")
        self.opacity_slider = QSlider(Qt.Orientation.Horizontal)
        self.opacity_slider.setMinimum(0)
        self.opacity_slider.setMaximum(100)
        
        current_opacity = int(self.config.get('bg_opacity', 0.8) * 100)
        self.opacity_slider.setValue(current_opacity)
        self.opacity_value_label = QLabel(f"{current_opacity}%")
        
        self.opacity_slider.valueChanged.connect(self.on_opacity_changed)
        
        opacity_layout.addWidget(self.opacity_label)
        opacity_layout.addWidget(self.opacity_slider)
        opacity_layout.addWidget(self.opacity_value_label)
        
        # Color Picker pentru starea PORNIT
        color_layout = QHBoxLayout()
        self.color_label = QLabel("Color when ON:")
        
        self.current_color_hex = self.config.get('on_color', '#FFD700')
        self.color_preview = QFrame()
        self.color_preview.setFixedSize(30, 30)
        self.color_preview.setStyleSheet(f"background-color: {self.current_color_hex}; border: 1px solid #888; border-radius: 4px;")
        
        self.color_btn = QPushButton("Select Color...")
        self.color_btn.clicked.connect(self.select_color)
        
        color_layout.addWidget(self.color_label)
        color_layout.addWidget(self.color_preview)
        color_layout.addWidget(self.color_btn)
        color_layout.addStretch()
        
        icons_layout = QVBoxLayout()
        icons_layout.addWidget(QLabel("Customize Selected Entity:"))
        
        icon_controls = QHBoxLayout()
        self.icon_combo = QComboBox()
        self.icon_combo.setMinimumWidth(200)
        self.icon_combo.currentIndexChanged.connect(self.on_combo_changed)
        
        icon_controls.addWidget(QLabel("Entity:"))
        icon_controls.addWidget(self.icon_combo)
        icon_controls.addStretch()
        
        name_controls = QHBoxLayout()
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Custom display name")
        self.name_edit.textChanged.connect(self.on_name_changed)
        name_controls.addWidget(QLabel("Name:"))
        name_controls.addWidget(self.name_edit)
        name_controls.addStretch()
        
        file_controls = QHBoxLayout()
        self.icon_btn = QPushButton("Select Custom Icon...")
        self.icon_btn.clicked.connect(self.change_combo_icon)
        self.icon_clear_btn = QPushButton("Clear Icon")
        self.icon_clear_btn.clicked.connect(self.clear_combo_icon)
        file_controls.addWidget(self.icon_btn)
        file_controls.addWidget(self.icon_clear_btn)
        file_controls.addStretch()
        
        color_controls = QHBoxLayout()
        color_controls.addWidget(QLabel("Color:"))
        self.entity_color_preview = QFrame()
        self.entity_color_preview.setFixedSize(20, 20)
        self.entity_color_preview.setStyleSheet("background-color: transparent; border: 1px dashed gray;")
        self.entity_color_btn = QPushButton("Select Custom Color...")
        self.entity_color_btn.clicked.connect(self.select_entity_color)
        self.entity_color_clear_btn = QPushButton("Clear Color")
        self.entity_color_clear_btn.clicked.connect(self.clear_entity_color)
        color_controls.addWidget(self.entity_color_preview)
        color_controls.addWidget(self.entity_color_btn)
        color_controls.addWidget(self.entity_color_clear_btn)
        color_controls.addStretch()
        
        sep_controls = QHBoxLayout()
        self.separator_cb = QCheckBox("Add visual separator below this entity")
        self.separator_cb.clicked.connect(self.on_separator_toggled)
        self.separator_cb.setEnabled(False)
        sep_controls.addWidget(self.separator_cb)
        sep_controls.addStretch()
        
        self.icon_path_label = QLabel("No custom icon selected.")
        self.icon_path_label.setStyleSheet("color: gray; font-size: 10px;")
        
        icons_layout.addLayout(icon_controls)
        icons_layout.addLayout(name_controls)
        icons_layout.addLayout(file_controls)
        icons_layout.addLayout(color_controls)
        icons_layout.addLayout(sep_controls)
        icons_layout.addWidget(self.icon_path_label)
        
        customize_layout.addLayout(opacity_layout)
        customize_layout.addSpacing(20)
        customize_layout.addLayout(color_layout)
        customize_layout.addSpacing(20)
        customize_layout.addLayout(icons_layout)
        customize_layout.addStretch()
        
        self.page_customize.setLayout(customize_layout)
        self.stacked_widget.addWidget(self.page_customize)
        
        content_layout.addWidget(self.stacked_widget)
        main_layout.addLayout(content_layout)
        
        # --- Buttons ---
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        self.save_btn = QPushButton("Save")
        self.save_btn.setFixedWidth(100)
        self.save_btn.clicked.connect(self.save_config)
        btn_layout.addWidget(self.save_btn)
        
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setFixedWidth(100)
        self.cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(self.cancel_btn)
        
        main_layout.addLayout(btn_layout)
        self.setLayout(main_layout)
        
        self.sidebar.setCurrentRow(0)

    def change_page(self, index):
        self.stacked_widget.setCurrentIndex(index)
        if index == 2:  # Customize tab
            self.refresh_icon_combo()

    def refresh_icon_combo(self):
        self.icon_combo.clear()
        for i in range(self.entities_tree.topLevelItemCount()):
            item = self.entities_tree.topLevelItem(i)
            if item.checkState(0) == Qt.CheckState.Checked:
                name = item.text(0)
                entity_id = item.text(1)
                self.icon_combo.addItem(f"{name} ({entity_id})", userData=entity_id)
        self.update_icon_path_label()

    def on_combo_changed(self):
        self.update_icon_path_label()
        entity_id = self.icon_combo.currentData()
        if entity_id:
            # Seteaza textul curent fără a emite semnalul de schimbare (dacă este deja blocat e okay, oricum e manual)
            self.name_edit.blockSignals(True)
            custom_name = self.custom_names.get(entity_id, "")
            if not custom_name:
                custom_name = self.ha_names.get(entity_id, "")
            self.name_edit.setText(custom_name)
            self.name_edit.blockSignals(False)
            self.name_edit.setEnabled(True)
            
            entity_color = self.custom_colors.get(entity_id)
            if entity_color:
                self.entity_color_preview.setStyleSheet(f"background-color: {entity_color}; border: 1px solid #888;")
            else:
                self.entity_color_preview.setStyleSheet("background-color: transparent; border: 1px dashed gray;")
                
            self.separator_cb.blockSignals(True)
            self.separator_cb.setChecked(self.entity_separators.get(entity_id, False))
            self.separator_cb.blockSignals(False)
            self.separator_cb.setEnabled(True)
        else:
            self.name_edit.clear()
            self.name_edit.setEnabled(False)
            self.entity_color_preview.setStyleSheet("background-color: transparent; border: 1px dashed gray;")
            self.separator_cb.setChecked(False)
            self.separator_cb.setEnabled(False)

    def on_separator_toggled(self, checked):
        entity_id = self.icon_combo.currentData()
        if entity_id:
            self.entity_separators[entity_id] = checked

    def on_name_changed(self, text):
        entity_id = self.icon_combo.currentData()
        if entity_id:
            # Dacă textul e identic cu cel din HA, nu salvăm custom
            if text.strip() == "" or text.strip() == self.ha_names.get(entity_id, ""):
                if entity_id in self.custom_names:
                    del self.custom_names[entity_id]
            else:
                self.custom_names[entity_id] = text.strip()
                
            # Update si in tree
            for i in range(self.entities_tree.topLevelItemCount()):
                item = self.entities_tree.topLevelItem(i)
                if item.text(1) == entity_id:
                    display_name = self.custom_names.get(entity_id, self.ha_names.get(entity_id, entity_id))
                    item.setText(0, display_name)
                    break

    def update_icon_path_label(self):
        entity_id = self.icon_combo.currentData()
        if entity_id:
            path = self.entity_icons.get(entity_id, "No custom icon")
            self.icon_path_label.setText(path)
        else:
            self.icon_path_label.setText("No entity selected")

    def select_entity_color(self):
        entity_id = self.icon_combo.currentData()
        if not entity_id:
            return
            
        current = self.custom_colors.get(entity_id, self.current_color_hex)
        color = QColorDialog.getColor(QColor(current), self, "Select Entity Color")
        if color.isValid():
            hex_color = color.name()
            self.custom_colors[entity_id] = hex_color
            self.entity_color_preview.setStyleSheet(f"background-color: {hex_color}; border: 1px solid #888;")
            
            if self.dock_window:
                for btn in self.dock_window.buttons:
                    if btn.entity_id == entity_id:
                        btn.entity_color = hex_color
                        btn.update_style()

    def clear_entity_color(self):
        entity_id = self.icon_combo.currentData()
        if not entity_id:
            return
            
        if entity_id in self.custom_colors:
            del self.custom_colors[entity_id]
            
        self.entity_color_preview.setStyleSheet("background-color: transparent; border: 1px dashed gray;")
        
        if self.dock_window:
            for btn in self.dock_window.buttons:
                if btn.entity_id == entity_id:
                    btn.entity_color = None
                    btn.update_style()
        else:
            self.icon_path_label.setText("No custom icon selected.")

    def change_combo_icon(self):
        entity_id = self.icon_combo.currentData()
        if not entity_id:
            QMessageBox.information(self, "Info", "Please select an entity from the dropdown first.")
            return
            
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Icon", "", "Images (*.png *.svg *.jpg)")
        if file_path:
            self.entity_icons[entity_id] = file_path
            self.update_icon_path_label()

    def clear_combo_icon(self):
        entity_id = self.icon_combo.currentData()
        if entity_id and entity_id in self.entity_icons:
            del self.entity_icons[entity_id]
            self.update_icon_path_label()

    def on_opacity_changed(self, v):
        self.opacity_value_label.setText(f"{v}%")
        if self.dock_window:
            self.dock_window.set_preview_opacity(v / 100.0)

    def select_color(self):
        initial_color = QColor(self.current_color_hex)
        color = QColorDialog.getColor(initial_color, self, "Select Color")
        if color.isValid():
            self.current_color_hex = color.name()
            self.color_preview.setStyleSheet(f"background-color: {self.current_color_hex}; border: 1px solid #888; border-radius: 4px;")
            if self.dock_window:
                self.dock_window.set_preview_color(self.current_color_hex)

    def reject(self):
        if self.dock_window:
            self.dock_window.clear_preview()
        super().reject()

    def load_entities(self):
        current_selection = set()
        for item in self.config.get('entities', []):
            current_selection.add(item['entity_id'])
            # Ignorăm iconițele auto-atribuite care încep cu 'icons/'
            if 'icon' in item and not item['icon'].startswith('icons/'):
                self.entity_icons[item['entity_id']] = item['icon']
            if 'custom_name' in item:
                self.custom_names[item['entity_id']] = item['custom_name']
            if 'on_color' in item:
                self.custom_colors[item['entity_id']] = item['on_color']
            if item.get('separator'):
                self.entity_separators[item['entity_id']] = True
                
        all_entities = self.ha_client.get_all_entities()
        
        for entity in all_entities:
            entity_id = entity['entity_id']
            ha_name = entity['attributes'].get('friendly_name', entity_id)
            self.ha_names[entity_id] = ha_name
            
            display_name = self.custom_names.get(entity_id, ha_name)
            
            item = QTreeWidgetItem([display_name, entity_id])
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            
            if entity_id in current_selection:
                item.setCheckState(0, Qt.CheckState.Checked)
            else:
                item.setCheckState(0, Qt.CheckState.Unchecked)
                
            self.entities_tree.addTopLevelItem(item)


    def save_config(self):
        # Sincronizăm mai întâi cu fișierul de pe disc pentru a nu pierde modificările făcute direct în Dock (ex. drag & drop, mutare fereastră)
        try:
            import json
            with open(self.config_path, 'r', encoding='utf-8') as f:
                disk_config = json.load(f)
                self.config['entities'] = disk_config.get('entities', self.config.get('entities', []))
                self.config['position'] = disk_config.get('position', self.config.get('position'))
        except Exception:
            pass

        self.config['ha_url'] = self.url_edit.text().strip()
        self.config['ha_token'] = self.token_edit.text().strip()
        
        selected_entities = []
        
        # Preluăm atributele entităților din Home Assistant pentru a afla domain și device_class
        all_entities = {e['entity_id']: e for e in self.ha_client.get_all_entities()}
        
        for i in range(self.entities_tree.topLevelItemCount()):
            item = self.entities_tree.topLevelItem(i)
            if item.checkState(0) == Qt.CheckState.Checked:
                entity_id = item.text(1)
                custom_name = self.custom_names.get(entity_id)
                icon_path = self.entity_icons.get(entity_id, "")
                custom_color = self.custom_colors.get(entity_id)
                has_sep = self.entity_separators.get(entity_id, False)
                
                ent = {'entity_id': entity_id}
                if custom_name:
                    ent['custom_name'] = custom_name
                if icon_path:
                    ent['icon'] = icon_path
                if custom_color:
                    ent['on_color'] = custom_color
                if has_sep:
                    ent['separator'] = True
                selected_entities.append(ent)
                
        # Obținem entitățile din config (citite proaspăt de pe disc la începutul funcției)
        existing_entities = self.config.get('entities', [])
        existing_order = [e['entity_id'] for e in existing_entities]
        
        # Dacă setul de entități bifate în UI este EXACT același cu setul din config,
        # înseamnă că utilizatorul nu a adăugat/scos nimic (ex: a modificat doar Lock Position).
        # În acest caz, nu mai construim lista din UI, ci pur și simplu o lăsăm pe cea de pe disc (care are ordinea perfectă).
        if set([e['entity_id'] for e in selected_entities]) == set(existing_order):
            final_entities = existing_entities
            
            # Totuși, trebuie să actualizăm proprietățile (nume, iconiță, culoare) dacă le-a modificat în UI
            for ent in final_entities:
                ui_ent = next((e for e in selected_entities if e['entity_id'] == ent['entity_id']), None)
                if ui_ent:
                    ent['custom_name'] = ui_ent.get('custom_name')
                    if not ent['custom_name'] and 'custom_name' in ent:
                        del ent['custom_name']
                        
                    ent['icon'] = ui_ent.get('icon')
                    if not ent['icon'] and 'icon' in ent:
                        del ent['icon']
                        
                    ent['on_color'] = ui_ent.get('on_color')
                    if not ent['on_color'] and 'on_color' in ent:
                        del ent['on_color']
                        
                    ent['separator'] = ui_ent.get('separator', False)
                    if not ent['separator'] and 'separator' in ent:
                        del ent['separator']
        else:
            # Dacă s-au bifat/debifat entități, aplicăm logica de îmbinare
            final_entities = []
            
            # 1. Adăugăm entitățile care existau deja, păstrând exact ordinea din config
            for e_id in existing_order:
                ent = next((e for e in selected_entities if e['entity_id'] == e_id), None)
                if ent:
                    final_entities.append(ent)
                    
            # 2. Adăugăm la final entitățile nou bifate
            for ent in selected_entities:
                if ent['entity_id'] not in existing_order:
                    final_entities.append(ent)
                
        if len(final_entities) > 10:
            QMessageBox.warning(self, "Limit", "Too many functions selected (maximum 10).")
            return
            
        self.config['entities'] = final_entities
        self.config['overlay'] = self.overlay_cb.isChecked()
        self.config['locked'] = self.locked_cb.isChecked()
        
        new_pos_text = self.position_combo.currentText()
        if self.config.get('dock_position') != new_pos_text:
            if 'position' in self.config:
                del self.config['position']
        self.config['dock_position'] = new_pos_text
        
        self.config['auto_hide'] = self.auto_hide_cb.isChecked()
        self.config['bg_opacity'] = self.opacity_slider.value() / 100.0
        self.config['on_color'] = self.current_color_hex
        
        self.set_startup_registry(self.start_with_windows_cb.isChecked())
        
        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4)
            # Emitere semnal pentru reîncărcare, fără a închide fereastra
            self.config_saved.emit()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error saving configuration:\n{e}")

    def update_dock_reference(self, new_dock):
        self.dock_window = new_dock

    def get_startup_registry_key(self, write=False):
        import winreg
        access = winreg.KEY_SET_VALUE | winreg.KEY_READ if write else winreg.KEY_READ
        return winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", 0, access)

    def check_startup_registry(self):
        import winreg
        try:
            key = self.get_startup_registry_key(write=False)
            winreg.QueryValueEx(key, "HASS_Dock")
            winreg.CloseKey(key)
            return True
        except FileNotFoundError:
            return False
            
    def set_startup_registry(self, enable):
        import winreg
        try:
            key = self.get_startup_registry_key(write=True)
            if enable:
                if getattr(sys, 'frozen', False):
                    command = f'"{sys.executable}"'
                else:
                    python_exe = sys.executable.replace("python.exe", "pythonw.exe")
                    script_path = os.path.abspath(sys.argv[0])
                    command = f'"{python_exe}" "{script_path}"'
                winreg.SetValueEx(key, "HASS_Dock", 0, winreg.REG_SZ, command)
            else:
                try:
                    winreg.DeleteValue(key, "HASS_Dock")
                except FileNotFoundError:
                    pass
            winreg.CloseKey(key)
        except Exception as e:
            print(f"Failed to update registry: {e}")
