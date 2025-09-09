# viztoatlas/scripts/create_types.py
import json
import os
from api_clients.atlas_client import AtlasClient

TYPE_DEFS_DIR = "type_defs"


def load_atlas_type_defs_from_dir(directory: str):
    """
    Loads all JSON files from a specified directory and returns them as a list of dictionaries.
    Each file is expected to contain a single Atlas type definition.

    Args:
        directory (str): The path to the directory containing the JSON files.

    Returns:
        list: A list of dictionaries, where each dictionary is an Atlas type definition.
              Returns an empty list if an error occurs.
    """
    type_defs = []
    if not os.path.exists(directory):
        print(f"Error: Directory '{directory}' not found.")
        return type_defs

    for filename in os.listdir(directory):
        if filename.endswith(".json"):
            file_path = os.path.join(directory, filename)
            try:
                with open(file_path, 'r') as f:
                    type_defs.append(json.load(f))
            except json.JSONDecodeError:
                print(f"Error: Invalid JSON in file '{filename}'. Skipping.")
            except Exception as e:
                print(f"An unexpected error occurred while processing '{filename}': {e}")

    return type_defs


def create_atlas_type_definitions_payload():
    """
    Loads all type definitions from JSON files and packages them for the Atlas API.

    Returns:
        dict: The complete dictionary of type definitions for the Atlas API.
    """
    entity_defs = load_atlas_type_defs_from_dir(TYPE_DEFS_DIR)

    if not entity_defs:
        print("No entity definitions were loaded. Aborting type creation.")
        return None

    return {
        "entityDefs": entity_defs,
        "relationshipDefs": [],
    }


def run_create_types():
    """
    Main function to create/update Atlas types for DataViz metadata.
    Designed to be run manually once.
    """
    atlas_client = AtlasClient()
    type_definitions = create_atlas_type_definitions_payload()

    if type_definitions is None:
        print("FAILURE: No type definitions to process.")
        return False

    response = atlas_client.create_or_update_types(type_definitions)

    if response:
        print("SUCCESS: DataViz Atlas types created/verified successfully.")
        return True
    else:
        print("FAILURE: Failed to create/update DataViz Atlas types.")
        return False


if __name__ == "__main__":
    run_create_types()