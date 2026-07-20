import requests
import logging

class HAClient:
    """
    Client pentru interacțiunea cu API-ul REST Home Assistant.
    """
    def __init__(self, url, token):
        self.url = url.rstrip('/')
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        }

    def get_state(self, entity_id):
        """
        Obține starea curentă a unei entități.
        """
        try:
            response = requests.get(
                f"{self.url}/api/states/{entity_id}", 
                headers=self.headers, 
                timeout=5
            )
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            logging.error(f"Eroare la obținerea stării pentru {entity_id}: {e}")
            return None

    def get_all_entities(self):
        """
        Obține lista tuturor entităților disponibile în Home Assistant.
        """
        try:
            response = requests.get(
                f"{self.url}/api/states", 
                headers=self.headers, 
                timeout=10
            )
            if response.status_code == 200:
                return response.json()
            return []
        except Exception as e:
            logging.error(f"Eroare la preluarea tuturor entităților: {e}")
            return []

    def toggle_entity(self, entity_id):
        """
        Schimbă starea (toggle) unei entități, detectând automat domeniul.
        """
        domain = entity_id.split('.')[0]
        data = {"entity_id": entity_id}
        try:
            response = requests.post(
                f"{self.url}/api/services/{domain}/toggle", 
                headers=self.headers, 
                json=data, 
                timeout=5
            )
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            logging.error(f"Eroare la toggle pentru {entity_id}: {e}")
            return None
