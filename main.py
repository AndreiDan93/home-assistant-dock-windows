import sys
import os
import json
import ctypes
from PyQt6.QtWidgets import (QApplication, QMessageBox, QSystemTrayIcon, 
                             QMenu, QStyle)
from PyQt6.QtGui import QAction, QIcon
from ha_client import HAClient
from dock_gui import DockWindow
from properties_gui import PropertiesDialog

def get_app_dir():
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    else:
        return os.path.dirname(os.path.abspath(__file__))

def get_resource_path(relative_path):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), relative_path)

APP_DIR = get_app_dir()
CONFIG_FILE = os.path.join(APP_DIR, 'config.json')

def create_default_config():
    """
    Creează un fișier de configurare implicit dacă nu există.
    """
    default_config = {
        "ha_url": "http://homeassistant.local:8123",
        "ha_token": "YOUR_LONG_LIVED_ACCESS_TOKEN",
        "bg_opacity": 0.8,
        "locked": False,
        "dock_position": "Right",
        "auto_hide": False,
        "position": {"x": 100, "y": 100},
        "entities": []
    }
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(default_config, f, indent=4)
    return default_config

class AppController:
    def __init__(self):
        self.app = QApplication(sys.argv)
        
        # Asigurăm o singură instanță
        from PyQt6.QtCore import QSharedMemory
        self.shared_memory = QSharedMemory("HASS_Dock_Single_Instance")
        if self.shared_memory.attach():
            # Memoria partajată există deja, deci altă instanță rulează
            QMessageBox.warning(None, "HASS Dock", "Application is already running! You can find it in the System Tray (near the clock).")
            sys.exit(0)
        self.shared_memory.create(1)
        
        # Nu dorim ca aplicația să se închidă atunci când închidem dock-ul (din greșeală),
        # ci să ruleze în continuare în System Tray.
        self.app.setQuitOnLastWindowClosed(False)
        
        app_icon_path = get_resource_path('app_icon.png')
        if os.path.exists(app_icon_path):
            self.app.setWindowIcon(QIcon(app_icon_path))
        
        self.load_config()
        
        self.needs_setup = False
        if self.config.get("ha_token", "") in ["YOUR_LONG_LIVED_ACCESS_TOKEN", ""]:
            self.needs_setup = True
            QMessageBox.warning(
                None, "Setup Required", 
                "Please enter the Home Assistant URL and API Key (Token) in the General section."
            )
            
        self.ha_client = HAClient(self.config['ha_url'], self.config['ha_token'])
        
        self.window = None
        
        self.setup_tray()
        self.show_dock()
        
        if self.needs_setup:
            self.show_properties()

    def load_config(self):
        if not os.path.exists(CONFIG_FILE):
            create_default_config()
            os.makedirs(os.path.join(APP_DIR, "icons"), exist_ok=True)
            QMessageBox.information(
                None, "Setup Required", 
                f"The configuration file {CONFIG_FILE} has been created.\n\n"
                "The settings window will now open for you to enter your Home Assistant details."
            )
            
        try:
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                self.config = json.load(f)
        except Exception as e:
            QMessageBox.critical(None, "Config Error", f"Could not read {CONFIG_FILE}:\n{e}")
            sys.exit(1)

    def setup_tray(self):
        self.tray_icon = QSystemTrayIcon(self.app)
        
        app_icon_path = get_resource_path('app_icon.png')
        if os.path.exists(app_icon_path):
            icon = QIcon(app_icon_path)
        else:
            icon = self.app.style().standardIcon(QStyle.StandardPixmap.SP_ComputerIcon)
            
        self.tray_icon.setIcon(icon)
        self.tray_icon.setToolTip("HASS Dock")
        
        self.tray_menu = QMenu()
        
        prop_action = self.tray_menu.addAction("Properties")
        prop_action.triggered.connect(self.show_properties)
        
        restart_action = self.tray_menu.addAction("Restart Dock")
        restart_action.triggered.connect(self.restart_dock)
        
        self.tray_menu.addSeparator()
        
        exit_action = self.tray_menu.addAction("Exit")
        exit_action.triggered.connect(self.exit_app)
        
        self.tray_icon.setContextMenu(self.tray_menu)
        self.tray_icon.activated.connect(self.tray_icon_activated)
        self.tray_icon.show()

    def tray_icon_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.show_properties()

    def show_dock(self):
        if self.window:
            self.window.close()
            
        self.load_config()
        self.window = DockWindow(self.config, CONFIG_FILE, self.ha_client)
        self.window.show()
        
        # Actualizăm referința din fereastra de proprietăți, dacă este deschisă
        if hasattr(self, 'prop_dialog') and self.prop_dialog.isVisible():
            self.prop_dialog.update_dock_reference(self.window)

    def show_properties(self):
        if hasattr(self, 'prop_dialog') and self.prop_dialog.isVisible():
            self.prop_dialog.activateWindow()
            return
            
        self.prop_dialog = PropertiesDialog(self.config, CONFIG_FILE, self.ha_client, self.window)
        self.prop_dialog.config_saved.connect(self.restart_dock)
        self.prop_dialog.show()

    def restart_dock(self):
        self.load_config()
        self.ha_client = HAClient(self.config.get('ha_url', ''), self.config.get('ha_token', ''))
        self.show_dock()

    def exit_app(self):
        if self.window:
            self.window.save_config()
        self.tray_icon.hide()
        self.app.quit()

    def run(self):
        sys.exit(self.app.exec())

def main():
    if os.name == 'nt':
        myappid = 'triky.hassdock.app.1.0'
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
        
    controller = AppController()
    controller.run()

if __name__ == "__main__":
    main()
