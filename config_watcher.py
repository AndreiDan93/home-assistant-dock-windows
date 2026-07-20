import json
import time
import os
import sys

with open('config_watcher.log', 'w') as log:
    last_mtime = 0
    while True:
        try:
            mtime = os.path.getmtime('config.json')
            if mtime != last_mtime:
                last_mtime = mtime
                with open('config.json', 'r') as f:
                    c = json.load(f)
                    entities = [e.get('entity_id') for e in c.get('entities', [])]
                    locked = c.get('locked')
                    log.write(f'Change detected! Locked: {locked}, Entities: {entities}\n')
                    log.flush()
        except Exception as e:
            log.write(f'Error {e}\n')
            log.flush()
        time.sleep(1)
