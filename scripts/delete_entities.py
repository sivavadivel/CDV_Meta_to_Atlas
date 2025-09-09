# viztoatlas/scripts/delete_entities.py
import sys
from api_clients.atlas_client import AtlasClient

# to run: python3 -m scripts.delete_entities


def run_delete_entities():
    """
    Main function to delete and purge Atlas entities of a specified type.
    """
    
    atlas_client = AtlasClient()

    # 1. Identify the type to delete entities from
    print("Enter the type of entities you would like to delete:")
    print("Options: dataviz_connection, dataviz_dataset, dataviz_visual, dataviz_process, dataviz_workspace, dataviz_visuals_process")
    data_type = input("Type: ")
    
    # 2. Get the GUIDs for the entities of that type
    result = atlas_client.get_entities_guids(data_type)
    entities = result.get("response", {}).get("entities", [])
    
    if not entities:
        print(f"No entities found for type '{data_type}'. Exiting.")
        sys.exit()

    guids = [entity['guid'] for entity in entities]
    print(f"Found {len(guids)} entities of type '{data_type}'.")
    
    # 3. Ask for confirmation before deleting
    confirmation = input("Are you sure you want to soft-delete and purge these entities? (y/n): ")
    if confirmation.lower() != 'y':
        print("Deletion cancelled. Exiting.")
        sys.exit()

    # 4. Perform soft-delete and purge for each entity
    for guid in guids:
        print(f"Processing entity with GUID: {guid}")
        
        # Soft delete the entity
        atlas_client.delete_entity_by_guid(guid)
        
        # Purge the entity
        atlas_client.purge_entity_by_guid(guid)
        
        print(f"Successfully deleted and purged entity: {guid}")
        
    print("\nAll specified entities have been deleted and purged.")


if __name__ == "__main__":
    run_delete_entities()