# viztoatlas/api_clients/atlas_client.py
import requests
import json
from config import ATLAS_BASE_URL, ATLAS_USERNAME, ATLAS_PASSWORD


class AtlasClient:
    """
    Client for interacting with the Apache Atlas REST API.
    Includes date conversion utility, and methods for type, entity, search, and deletion.
    """

    def __init__(self):
        self.base_url = ATLAS_BASE_URL
        self.auth = (ATLAS_USERNAME, ATLAS_PASSWORD)
        self.headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    def _make_request(self, method, endpoint, data=None, params=None):
        """Internal helper to make requests to Atlas API."""
        url = f"{self.base_url}/api/atlas/v2/{endpoint}"
        print(f"DEBUG: Making Atlas {method} request to {url}")
        try:
            response = requests.request(
                method,
                url,
                headers=self.headers,
                auth=self.auth,
                data=json.dumps(data) if data else None,
                params=params,
            )
            response.raise_for_status()
            return {"status": "SUCCESS", "response": response.json()}
        except requests.exceptions.HTTPError as e:
            error_details = {
                "status": "FAILED",
                "error_code": e.response.status_code,
                "error_message": e.response.text,
            }
            print(
                f"ERROR: HTTP Error for Atlas {endpoint}: {error_details.get('error_code')} - {error_details.get('error_message')}"
            )
            return error_details
        except requests.exceptions.RequestException as e:
            print(
                f"ERROR: An unexpected error occurred during Atlas API call to {endpoint}: {e}"
            )
            return {"status": "FAILED", "error_message": str(e)}

    def create_or_update_types(self, type_defs_payload):
        """
        Sends a type definition payload to Atlas.
        Handles 409 Conflict specifically for "type already exists" error.
        """
        response_data = self._make_request(
            "POST", "types/typedefs", data=type_defs_payload
        )
        if (
            response_data.get("status") == "FAILED"
            and response_data.get("error_code") == 409
        ):
            try:
                error_json = json.loads(response_data.get("error_message"))
                if error_json.get("errorCode") == "ATLAS-409-00-001":
                    return {
                        "status": "ALREADY_EXISTS",
                        "message": error_json.get("errorMessage"),
                    }
            except (json.JSONDecodeError, AttributeError):
                pass  # Not a standard Atlas 409 error or message not JSON
        return response_data

    def create_or_update_entity(self, entity_payload):
        """Sends an entity payload to Atlas."""
        print(
            f"  Attempting to create/update Atlas entity for {entity_payload['entity']['typeName']}: {entity_payload['entity']['attributes'].get('name', '')}"
        )
        return self._make_request("POST", "entity", data=entity_payload)

    def get_entities_guids(self, entity_type_name):
        """Gets an GUIDs from Atlas."""
        return self._make_request("GET", f"search/basic/?typeName={entity_type_name}")

    def delete_entity_by_guid(self, guid):
        """Sends an entity payload to Atlas."""
        return self._make_request("DELETE", f"entity/guid/{guid}")

    def purge_entity_by_guid(self, guid):

        url = f"{self.base_url}/api/atlas/admin/purge/"
        method = "PUT"
        payload = [guid]

        print("this is the payload: ", payload)

        try:
            # Make the actual HTTP request
            # The 'data' parameter must be a JSON string.
            response = requests.request(
                method,
                url,
                headers=self.headers,
                auth=self.auth,
                data=json.dumps(payload),  # Convert the list of GUIDs to a JSON string
            )

            # Raise an HTTPError for bad responses (4xx or 5xx status codes)
            response.raise_for_status()

            # If the request was successful, attempt to parse the JSON response.
            # Some purge APIs might return an empty body on success, so check if content exists.
            return {
                "status": "SUCCESS",
                "response": response.json() if response.content else {},
            }

        except requests.exceptions.HTTPError as e:
            # Handle HTTP errors (e.g., 400 Bad Request, 401 Unauthorized, 403 Forbidden, 404 Not Found)
            error_details = {
                "status": "FAILED",
                "error_code": e.response.status_code,
                "error_message": e.response.text,
            }
            print(
                f"ERROR: HTTP Error during purge for GUID {guid}: {error_details.get('error_code')} - {error_details.get('error_message')}"
            )
            return error_details

        except requests.exceptions.RequestException as e:
            # Handle other request-related errors (e.g., network issues, timeouts, DNS errors)
            print(
                f"ERROR: An unexpected error occurred during Atlas API purge for GUID {guid}: {e}"
            )
            return {"status": "FAILED", "error_message": str(e)}

    def delete_type_defs(self, entity_type_names: list[str]):
        """
        Deletes entity type definitions from Atlas.

        Args:
            entity_type_names: A list of entity type names to delete (e.g., ["dataviz_connection", "dataviz_workspace"]).

        Returns:
            A dictionary indicating the status and response of the deletion.
        """
        type_defs_payload = {
            "enumDefs": [],
            "structDefs": [],
            "classificationDefs": [],
            "entityDefs": [{"name": name} for name in entity_type_names],
            "relationshipDefs": [],
            "businessMetadataDefs": [],
        }

        print(f"Attempting to delete Atlas entity types: {entity_type_names}")
        return self._make_request("DELETE", "types/typedefs", data=type_defs_payload)


    def search_by_qualified_name(self, qualified_name, type_name):
        """Gets an tables from Atlas, returning a 'failure' response on error."""
        try:
            # The _make_request method is expected to raise an exception on HTTP errors
            return self._make_request(
                "GET",
                f"entity/uniqueAttribute/type/{type_name}?attr:qualifiedName={qualified_name}",
            )
        except requests.exceptions.HTTPError as e:
            # This block catches HTTP errors (e.g., 400, 404, 500)
            print(f"An HTTP error occurred: {e}")
            return "failure"
        except Exception as e:
            # This is a generic catch-all for any other exceptions
            print(f"An unexpected error occurred: {e}")
            return "failure"
