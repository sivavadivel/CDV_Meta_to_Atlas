# viztoatlas/api_clients/dataviz_client.py
import requests
from config import DATAVIZ_BASE_URL, DATAVIZ_API_KEY

class DataVizClient:
    """
    Client for interacting with the Cloudera DataViz Admin API.
    """
    def __init__(self):
        self.base_url = DATAVIZ_BASE_URL
        self.headers = {
            'accept': 'application/json',
            'authorization': f'apikey {DATAVIZ_API_KEY}'
        }

    def _make_request(self, endpoint):
        """Internal helper to make GET requests to DataViz API."""
        url = f"{self.base_url}/arc/adminapi/v1/{endpoint}"
        print(f"DEBUG: Fetching data from DataViz: {url}")
        try:
            response = requests.get(url, headers=self.headers)
            response.raise_for_status() # Raise an HTTPError for bad responses (4xx or 5xx)
            return response.json()
        except requests.exceptions.HTTPError as e:
            print(f"ERROR: HTTP Error for DataViz {endpoint}: {e.response.status_code} - {e.response.text}")
            return None
        except requests.exceptions.RequestException as e:
            print(f"ERROR: An unexpected error occurred during DataViz API call to {endpoint}: {e}")
            return None

    def get_workspaces(self):
        """Retrieves all workspaces from DataViz."""
        return self._make_request("workspaces")

    def get_visuals(self):
        """Retrieves all visuals (dashboards/charts) from DataViz."""
        return self._make_request("visuals")
    
    def get_datasets(self):
        """Retrieves all datasets from DataViz."""
        return self._make_request("datasets?detail=true")
    
    def get_connections(self):
        """Retrieves all connections from DataViz."""
        return self._make_request("connections")
    
    def get_connection_by_id(self, id):
        """Retrieves all connection from DataViz by ID."""
        return self._make_request(f"connections/{id}")