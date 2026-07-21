# Home Assistant Dock

This is a custom desktop dock built with Python and PyQt6, designed to control Home Assistant entities (e.g., lights, switches) directly from your Windows desktop.

The window is transparent, frameless, always stays on top of other windows, and supports Drag-and-Drop as well as opacity customization.

<img width="2559" height="1378" alt="image" src="https://github.com/user-attachments/assets/a1864824-8140-43e2-8371-d1ca0afbedff" />
<img width="206" height="462" alt="image" src="https://github.com/user-attachments/assets/6a7283fa-106a-4cdd-9c2e-040be04aab99" />
<img width="601" height="531" alt="image" src="https://github.com/user-attachments/assets/bce8e30e-ca1c-4f46-ada3-1e5cbbdfb588" />
<img width="598" height="530" alt="image" src="https://github.com/user-attachments/assets/d5a3e7a9-15d5-40ce-abe2-45e7f8a1b5f0" />
<img width="600" height="534" alt="image" src="https://github.com/user-attachments/assets/fcba20b7-1615-4536-ae4a-af47390f3443" />





## How to Run

You have two options to run the application: using the pre-built standalone executable or running it directly from the Python source code.

### Option A: Using the Standalone Executable (.exe)
This is the easiest method if you don't want to install Python or any dependencies.
1. Download or locate the `HASS_Dock.exe` file (typically found in the `dist/` folder if you built it yourself).
2. Double-click the `.exe` file to run it.
3. Upon first launch, it will automatically generate a `config.json` file in the same folder and exit, prompting you to configure it.
4. Proceed to the **Configuration (`config.json`)** step below, then run the executable again.

### Option B: Running from Python Source Code
If you prefer to run the script directly, you need **Python 3** (version 3.9 or newer is recommended).
1. Open a terminal (Command Prompt or PowerShell) in this folder.
2. Run the following command to install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   *(The libraries used are `requests` for the REST API and `PyQt6` for the GUI).*
3. After configuring `config.json` (see below), run the application:
   ```bash
   python main.py
   ```
   If you don't want the console window to appear on Windows, run it with `pythonw`:
   ```bash
   pythonw main.py
   ```

## Configuration (`config.json`)

On the first run, the application will automatically create a `config.json` file with predefined mock data and will stop to let you configure it.

To configure it manually, open `config.json` and modify the following fields:

- `ha_url`: The URL of your Home Assistant instance (e.g., `http://192.168.1.100:8123` or `https://ha.yourdomain.com`).
- `ha_token`: Your **Long-Lived Access Token** from Home Assistant.
  *(To get it: Go to Home Assistant -> Your Profile (bottom left corner) -> "Security" tab -> "Long-Lived Access Tokens" -> Create Token.)*
- `entities`: A list of the entities you want to control.
  - `entity_id`: The ID of the entity (e.g., `light.living_room`).
  - `icon`: The path to a local icon (`.png` or `.svg`). If the file does not exist, the app will use the first few letters of the name as fallback text. You can create an `icons/` folder next to the app to keep your icons organized.
  - `separator`: (Optional) Set to `true` to insert a separator line instead of a button.
  - `custom_name`: (Optional) Provide a custom display name.

### Example `config.json`:
```json
{
    "ha_url": "http://homeassistant.local:8123",
    "ha_token": "YOUR_LONG_LIVED_ACCESS_TOKEN",
    "bg_opacity": 0.56,
    "locked": false,
    "entities": [
        {
            "entity_id": "light.desk",
            "icon": "icons/lightbulb.png"
        },
        {
            "entity_id": "switch.fan",
            "icon": "icons/fan.png"
        }
    ],
    "overlay": false,
    "auto_hide": true,
    "on_color": "#59f1ff",
    "dock_position": "Right",
    "position": {
        "x": 100,
        "y": 100
    }
}
```

## How to Use

1. **Moving the window (Drag-and-Drop):** Left-click anywhere on the translucent background (where there are no buttons) and drag the window to your desired location on the screen.
2. **Toggle entities:** Left-click on any button to toggle the state (ON/OFF) of that entity. The visual indicator (background/border color) will update immediately and sync with the actual server state within 1 second. The app also polls the states every 5 seconds to reflect changes made from elsewhere.
3. **Context Menu / Settings:** Right-click on the Dock background to access a graphical properties menu where you can visually adjust:
   - Your Home Assistant URL and Token
   - Appearance settings (Colors, Background opacity)
   - Layout settings (Lock position, Auto-hide, Overlay)
   - Entities list (Add, Edit, Remove, Reorder)
   - Dock alignment

> **Note:** The current position, lock state, and opacity level are automatically saved to `config.json` whenever you change them or close the application, so the Dock will open in the exact same configuration on the next run.

## Support

If you find this project helpful and want to support its development, consider buying me a coffee or becoming a patron!

[![Support on Patreon](https://img.shields.io/badge/Patreon-Support-F96854?style=for-the-badge&logo=patreon)](https://www.patreon.com/cw/AndreiD993)
