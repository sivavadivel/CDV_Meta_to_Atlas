# viztoatlas/scripts/update_entities.py
from api_clients.atlas_client import AtlasClient
from api_clients.dataviz_client import DataVizClient

# Atlas Client instantiation
atlas_client = AtlasClient()
dataviz_client = DataVizClient()

def get_atlas_entity_count(entity_type: str) -> int:
    """
    Retrieves the approximate count of entities from Atlas for a given entity type.
    """
    try:
        response = atlas_client.get_entities_guids(entity_type_name=entity_type)
        return response.get("response", {}).get("approximateCount", 0)
    except Exception:
        return 0

def get_atlas_ids(entity_type: str) -> list[str]:
    """
    Retrieves a list of entity IDs from Atlas for a given entity type.
    """
    try:
        atlas_entity_name = f"dataviz_{entity_type}"
        data = atlas_client.get_entities_guids(atlas_entity_name)
        id_list = [
            entity["attributes"]["id"]
            for entity in data.get("response", {}).get("entities", [])
            if "attributes" in entity and "id" in entity["attributes"]
        ]
        return sorted(id_list)
    except Exception:
        return []

def get_dataviz_ids(entity_type: str) -> list[str]:
    """
    Retrieves a list of entity IDs from DataViz for a given entity type.
    """
    try:
        method_name = f"get_{entity_type}s"
        method_to_call = getattr(dataviz_client, method_name, None)
        if not method_to_call:
            return []
        
        data = method_to_call()
        id_list = [item["id"] for item in data if "id" in item]
        return sorted(id_list)
    except Exception:
        return []

def delete_entities(entity_type: str, ids_to_delete: set[str]):
    """
    Deletes entities from Atlas that are no longer present in DataViz.
    """
    if not ids_to_delete:
        return

    for entity_id in ids_to_delete:
        try:
            atlas_entity_name = f"dataviz_{entity_type}"
            search_response = atlas_client.get_entities_guids(atlas_entity_name)
            
            guid_to_delete = None
            for entity in search_response.get("response", {}).get("entities", []):
                if entity.get("attributes", {}).get("id") == entity_id:
                    guid_to_delete = entity.get("guid")
                    break

            if guid_to_delete:
                atlas_client.delete_entity_by_guid(guid_to_delete)
                atlas_client.purge_entity_by_guid(guid_to_delete)
        except Exception as e:
            print(f"Error deleting Atlas entity with ID {entity_id}: {e}")

def compare_entities(entity_type: str):
    """
    Compares entities between Atlas and DataViz for a given entity type and handles deletions.
    """
    dataviz_count_method = getattr(dataviz_client, f"get_{entity_type}s", None)
    if not dataviz_count_method:
        return

    dataviz_ids = get_dataviz_ids(entity_type)
    atlas_ids = get_atlas_ids(entity_type)

    if sorted(dataviz_ids) != sorted(atlas_ids):
        ids_in_atlas_not_in_dataviz = set(atlas_ids) - set(dataviz_ids)
        ids_in_dataviz_not_in_atlas = set(dataviz_ids) - set(atlas_ids)

        if ids_in_atlas_not_in_dataviz:
            delete_entities(entity_type, ids_in_atlas_not_in_dataviz)
        
        if ids_in_dataviz_not_in_atlas:
            # TODO: Add logic here to call the ingest script for new entities
            pass

def main():
    """
    Main function to orchestrate the comparison of entities between Atlas and DataViz.
    """
    entity_types_to_compare = [
        "connection",
        "dataset",
        "workspace",
        "visual",
        # "process", # Uncomment if you have a get_processes method in DataVizClient
        # "visuals_process", # Uncomment if you have a get_visuals_processes method in DataVizClient
    ]

    for entity_type in entity_types_to_compare:
        compare_entities(entity_type)

if __name__ == "__main__":
    main()