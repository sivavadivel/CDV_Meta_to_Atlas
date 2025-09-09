# viztoatlas/scripts/delete_types.py
import sys
from api_clients.atlas_client import AtlasClient


def confirm_deletion(type_names: list[str]) -> bool:
    """
    Asks the user for confirmation before proceeding with type deletion.
    """
    print("\n--- WARNING: PERMANENT DELETION ---")
    print(f"You are about to delete the following Atlas types: {', '.join(type_names)}")
    print("This action will also delete all entities belonging to these types.")
    confirmation = input("Are you absolutely sure you want to proceed? Type 'y' to confirm: ")
    return confirmation.lower() == 'y'


def run_delete_types():
    """
    Main function to delete specific Atlas entity types.
    """
    atlas_client = AtlasClient()

    # Define the Atlas entity types to delete
    types_to_delete = [
        "dataviz_connection",
        "dataviz_dataset",
        "dataviz_workspace",
        "dataviz_visual",
        "dataviz_process",
        "dataviz_visuals_process",
    ]

    if not types_to_delete:
        print("No entity types specified for deletion. Exiting.")
        sys.exit(0)

    if not confirm_deletion(types_to_delete):
        print("Entity type deletion cancelled by user.")
        sys.exit(0)

    print("\nAttempting to delete all specified entity types...")
    response = atlas_client.delete_type_defs(entity_type_names=types_to_delete)

    if response.get("status") == "SUCCESS":
        print(f"Successfully initiated deletion for entity types: {types_to_delete}")
        print("Note: Deletion in Atlas is often asynchronous. It might take time for types and associated entities to be fully removed.")
    else:
        print(f"Failed to delete entity types. Error: {response.get('error_message', 'Unknown error')}")
        if response.get("error_code") == 400 and "Cannot delete AtlasType" in response.get("error_message", ""):
            print("Error: This often means there are still entities associated with the types or dependencies exist. Consider deleting entities first.")
        elif response.get("error_code") == 404:
            print("Error: One or more of the specified types might not exist in Atlas.")


if __name__ == "__main__":
    run_delete_types()