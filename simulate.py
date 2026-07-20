import sys
import time
from PyQt6.QtWidgets import QApplication
from main import AppController

app = QApplication(sys.argv)
controller = AppController()
controller.show_dock()

print("Initial config:", controller.config['entities'])

# Simulate dragging item 0 to item 1
entities = controller.config['entities']
item = entities.pop(0)
entities.insert(1, item)
controller.window.save_config()

print("After drag config:", controller.config['entities'])

# Simulate checking lock and saving
controller.show_properties()
controller.prop_dialog.locked_cb.setChecked(True)
controller.prop_dialog.save_config()

print("After property save config:", controller.config['entities'])
