# viztoatlas/scripts/ingest_entities.py
from api_clients.dataviz_client import DataVizClient
from api_clients.atlas_client import AtlasClient
from scripts.helper import to_epoch_milliseconds, get_connection_type_name
from config import ATLAS_NAMESPACE_NAME


"""
Use this script in a schedule to pull in new entities that have been created in data viz.
"""


def generate_workspace_entity_payload(workspace_data):
    """
    Creates an Atlas entity payload for a DataViz workspace.
    """
    qualified_name = f"dataviz_workspace:{workspace_data['name'].replace(' ', '_')}-{workspace_data['id']}@{ATLAS_NAMESPACE_NAME}"
    return {
        "entity": {
            "typeName": "dataviz_workspace",
            "attributes": {
                "qualifiedName": qualified_name,
                "name": workspace_data["name"],
                "id": workspace_data["id"],
                "description": workspace_data.get("desc", ""),
            },
        }
    }


def generate_connection_entity_payload(connection_data):
    """
    Creates an Atlas entity payload for a DataViz connection.
    """
    qualified_name = f"dataviz_connection:{connection_data['name'].replace(' ', '_')}-{connection_data['id']}@{ATLAS_NAMESPACE_NAME}"
    return {
        "entity": {
            "typeName": "dataviz_connection",
            "attributes": {
                "qualifiedName": qualified_name,
                "name": connection_data["name"],
                "id": connection_data["id"],
                "description": connection_data.get("desc", ""),
            },
        }
    }


def generate_visual_entity_payload(visual_data):
    """
    Creates an Atlas entity payload for a DataViz visual.
    """
    qualified_name = f"dataviz_visual:{visual_data['title'].replace(' ', '_')}-{visual_data['id']}@{ATLAS_NAMESPACE_NAME}"
    associated_workspace_qualified_name = f"dataviz_workspace:{visual_data['workspace_name'].replace(' ', '_')}-{visual_data['workspace_id']}@{ATLAS_NAMESPACE_NAME}"

    created_epoch = to_epoch_milliseconds(visual_data.get("created"))
    updated_epoch = to_epoch_milliseconds(visual_data.get("updated"))

    return {
        "entity": {
            "typeName": "dataviz_visual",
            "attributes": {
                "qualifiedName": qualified_name,
                "name": visual_data["title"],
                "id": visual_data["id"],
                "type": visual_data["type"],
                "description": visual_data.get("description", ""),
                "created": created_epoch,
                "createdBy": visual_data.get("created_by"),
                "updated": updated_epoch,
                "updatedBy": visual_data.get("updated_by"),
                "datasetId": visual_data.get("dataset_id"),
                "datasetName": visual_data.get("dataset_name"),
                "dataConnectionName": visual_data.get("dataconn_name"),
                "permissions": visual_data.get("perm"),
                "associatedWorkspace": {
                    "typeName": "dataviz_workspace",
                    "uniqueAttributes": {
                        "qualifiedName": associated_workspace_qualified_name
                    },
                },
            },
        }
    }


def generate_dataset_entity_payload(dataset_data):
    """
    Creates an Atlas entity payload for a DataViz dataset.
    Handles optional linking to source tables and columns.
    """
    dataviz_client = DataVizClient()
    atlas_client = AtlasClient()

    dataset_name_cleaned = (
        dataset_data.get("name", "unknown_dataset")
        .replace(" ", "_")
        .replace("/", "_")
        .replace(".", "_")
    )
    dataset_id = dataset_data.get("id", "unknown_id")
    qualified_name = (
        f"dataviz_dataset:{dataset_name_cleaned}-{dataset_id}@{ATLAS_NAMESPACE_NAME}"
    )

    created_epoch = to_epoch_milliseconds(dataset_data.get("created"))
    updated_epoch = to_epoch_milliseconds(dataset_data.get("updated"))

    payload = {
        "entity": {
            "typeName": "dataviz_dataset",
            "attributes": {
                "qualifiedName": qualified_name,
                "name": dataset_data.get("name", "Unnamed Dataset"),
                "id": dataset_data.get("id"),
                "type": dataset_data.get("type"),
                "description": dataset_data.get("description", ""),
                "created": created_epoch,
                "createdBy": dataset_data.get("created_by"),
                "updated": updated_epoch,
                "updatedBy": dataset_data.get("updated_by"),
                "detail": dataset_data.get("detail"),
                "dataConnectionId": dataset_data.get("dc_id"),
                "dataConnectionName": dataset_data.get("dc_name"),
                "logicalViewName": dataset_data.get("lvname"),
                "sourceTables": [],
                "sourceColumns": [],
            },
        }
    }

    source_table_qualified_name = None
    source_table_type = None

    connection_id = dataset_data.get("dc_id")
    dataset_detail = dataset_data.get("detail")
    columns_used_data = dataset_data.get("info", [{}])[0].get("columns", [])

    if dataset_detail and connection_id:
        source_table_qualified_name = f"{dataset_detail.strip()}@{ATLAS_NAMESPACE_NAME}"

        try:
            # Check if the table exists in Atlas as a known table type
            table_type_priorities = ["iceberg_table", "spark_table", "hive_table"]
            for table_type in table_type_priorities:
                search_results = atlas_client.search_by_qualified_name(
                    qualified_name=source_table_qualified_name, type_name=table_type
                )
                if "response" in search_results:
                    source_table_type = table_type
                    break
        except Exception:
            pass

        if not source_table_type:
            # Fallback to connection type if Atlas search fails
            try:
                connection_details = dataviz_client.get_connection_by_id(connection_id)
                if connection_details and connection_details[0]:
                    connection_type = get_connection_type_name(connection_details[0].get("type"))
                    if connection_type not in ["mysql", "postgresql", "rdbms"]:
                        source_table_type = f"{connection_type}_table"
            except Exception:
                pass

    if source_table_qualified_name and source_table_type:
        payload["entity"]["attributes"]["sourceTables"].append(
            {
                "typeName": source_table_type,
                "uniqueAttributes": {"qualifiedName": source_table_qualified_name},
            }
        )
        for column_info in columns_used_data:
            column_name = column_info.get("name")
            if column_name:
                column_qualified_name = f"{source_table_qualified_name.split('@')[0]}.{column_name}@{ATLAS_NAMESPACE_NAME}"
                
                atlas_column_type = None
                if source_table_type == "hive_table":
                    atlas_column_type = "hive_column"
                elif source_table_type == "spark_table":
                    atlas_column_type = "spark_column"
                elif source_table_type == "iceberg_table":
                    atlas_column_type = "iceberg_column"

                if atlas_column_type:
                    payload["entity"]["attributes"]["sourceColumns"].append(
                        {
                            "typeName": atlas_column_type,
                            "uniqueAttributes": {"qualifiedName": column_qualified_name},
                        }
                    )
    return payload


def run_ingest_entities():
    """
    Main function to retrieve DataViz data and ingest/update entities in Atlas.
    Designed to be scheduled periodically.
    """
    dataviz_client = DataVizClient()
    atlas_client = AtlasClient()

    workspaces = dataviz_client.get_workspaces()
    visuals = dataviz_client.get_visuals()
    datasets = dataviz_client.get_datasets()
    connections = dataviz_client.get_connections()

    if not any([workspaces, visuals, datasets, connections]):
        return False

    # Ingest Connections
    for connection_data in connections:
        connection_payload = generate_connection_entity_payload(connection_data)
        atlas_client.create_or_update_entity(connection_payload)

    # Ingest Workspaces
    for workspace_data in workspaces:
        entity_payload = generate_workspace_entity_payload(workspace_data)
        atlas_client.create_or_update_entity(entity_payload)

    # Ingest Visuals
    for visual_data in visuals:
        entity_payload = generate_visual_entity_payload(visual_data)
        atlas_client.create_or_update_entity(entity_payload)

    # Ingest Datasets
    for dataset_data in datasets:
        entity_payload = generate_dataset_entity_payload(dataset_data)
        atlas_client.create_or_update_entity(entity_payload)

    return True


if __name__ == "__main__":
    run_ingest_entities()