import os
import urllib.request
import re

icons_dir = 'icons'
os.makedirs(icons_dir, exist_ok=True)

icons = {
    # Generic & System
    'home.svg': 'home',
    'ha.svg': 'home-assistant',
    'settings.svg': 'cog',
    'network.svg': 'router-wireless',
    'battery.svg': 'battery',
    'power.svg': 'flash',
    'power_socket.svg': 'power-socket-eu',
    'switch.svg': 'toggle-switch',

    # Climate & AC
    'ac.svg': 'air-conditioner',
    'thermostat.svg': 'thermostat',
    'fan.svg': 'fan',
    'ceiling_fan.svg': 'ceiling-fan',
    'heater.svg': 'radiator',
    'water_heater.svg': 'water-boiler',
    'air_purifier.svg': 'air-purifier',
    'fireplace.svg': 'fireplace',

    # Lights
    'light.svg': 'lightbulb',
    'chandelier.svg': 'chandelier',
    'desk_lamp.svg': 'desk-lamp',
    'floor_lamp.svg': 'floor-lamp',
    'led_strip.svg': 'led-strip',
    'ceiling_light.svg': 'ceiling-light',

    # Security & Access
    'alarm.svg': 'shield-home',
    'lock.svg': 'lock',
    'camera.svg': 'cctv',
    'door.svg': 'door',
    'door_sensor.svg': 'door-open',
    'window.svg': 'window-closed',
    'garage.svg': 'garage',
    'gate.svg': 'gate',

    # Sensors
    'motion.svg': 'motion-sensor',
    'temperature.svg': 'thermometer',
    'humidity.svg': 'water-percent',
    'smoke.svg': 'fire',
    'leak.svg': 'water-alert',
    'illuminance.svg': 'brightness-6',

    # Appliances
    'vacuum.svg': 'robot-vacuum',
    'washing_machine.svg': 'washing-machine',
    'tumble_dryer.svg': 'tumble-dryer',
    'fridge.svg': 'fridge',
    'dishwasher.svg': 'dishwasher',
    'stove.svg': 'stove',
    'microwave.svg': 'microwave',
    'coffee_maker.svg': 'coffee-maker',

    # Media & Entertainment
    'tv.svg': 'television',
    'speaker.svg': 'speaker',
    'cast.svg': 'cast',
    'game_console.svg': 'gamepad-variant',
    'pc.svg': 'desktop-tower-monitor',
    'projector.svg': 'projector',
    
    # Outdoor & Energy
    'sprinkler.svg': 'sprinkler',
    'solar_panel.svg': 'solar-panel',
    'pool.svg': 'pool',
    'mailbox.svg': 'mailbox',
    'grill.svg': 'grill'
}

base_url = 'https://raw.githubusercontent.com/Templarian/MaterialDesign/master/svg/'

for filename, mdi_name in icons.items():
    url = f"{base_url}{mdi_name}.svg"
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        response = urllib.request.urlopen(req)
        svg_content = response.read().decode('utf-8')
        
        # Modify SVG to ensure width, height, and white fill
        svg_content = re.sub(r'<svg', '<svg width="24" height="24" fill="white"', svg_content)
        
        filepath = os.path.join(icons_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(svg_content)
        print(f"Downloaded {filename}")
    except Exception as e:
        print(f"Failed to download {filename}: {e}")

print('Done.')
