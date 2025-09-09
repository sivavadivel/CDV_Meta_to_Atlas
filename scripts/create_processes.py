# viztoatlas/scripts/create_processes.py
from api_clients.dataviz_client import DataVizClient
from api_clients.atlas_client import AtlasClient
from scripts.helper import to_epoch_milliseconds
from config import ATLAS_NAMESPACE_NAME


"""
Use this script to generate the processes that will create the lineage.
"""


def generate_dataviz_process_payload(dataset_data, table_type, source_table_name):
    """
    Creates an Atlas entity payload for a custom dataviz_process.
    This process links a Hive table (input) to a DataViz dataset (output).
    """

    dataviz_dataset_qualified_name = f"dataviz_dataset:{dataset_data['name'].replace(' ', '_')}-{dataset_data['id']}@{ATLAS_NAMESPACE_NAME}"
    
    # Generate a unique qualifiedName for the process
    created_timestamp = dataset_data.get('created')
    epoch_time = to_epoch_milliseconds(created_timestamp)

    # Generate Qualified Names
    source_table_qualified_name = f"{source_table_name}@{ATLAS_NAMESPACE_NAME}"
    process_qualified_name = f"dataviz_dataset_{source_table_name}@{ATLAS_NAMESPACE_NAME}:{epoch_time}"
    
    return {
        "entity": {
            "typeName": "dataviz_process",
            "attributes": {
                "qualifiedName": process_qualified_name,
                "name": process_qualified_name,
                "description": f"Process representing the DataViz dataset '{dataset_data['name']}' directly accessing/querying the Hive table '{source_table_qualified_name}'.",
                "inputs": [
                    {
                        "typeName": table_type,
                        "uniqueAttributes": {
                            "qualifiedName": source_table_qualified_name
                        }
                    }
                ],
                "outputs": [
                    {
                        "typeName": "dataviz_dataset",
                        "uniqueAttributes": {
                            "qualifiedName": dataviz_dataset_qualified_name
                        }
                    }
                ]
            }
        }
    }


def generate_dataviz_visual_process_payload(visual_data):
    """
    Creates an Atlas entity payload for a custom dataset to visual process.
    """

    dataviz_visual_qualified_name = f"dataviz_visual:{visual_data['title'].replace(' ', '_')}-{visual_data['id']}@{ATLAS_NAMESPACE_NAME}"
    
    # Generate a unique qualifiedName for the process
    created_timestamp = visual_data.get('created')
    epoch_time = to_epoch_milliseconds(created_timestamp)

    # Generate Qualified Names
    source_dataset_qualified_name = f"dataviz_dataset:{visual_data['dataset_name'].replace(' ', '_')}-{visual_data['dataset_id']}@{ATLAS_NAMESPACE_NAME}" 
    process_qualified_name = f"dataviz_visual_{source_dataset_qualified_name}:{epoch_time}"
    
    return {
        "entity": {
            "typeName": "dataviz_visuals_process",
            "attributes": {
                "qualifiedName": process_qualified_name,
                "name": process_qualified_name,
                "description": f"Process representing the DataViz visual '{visual_data['title']}' directly accessing data from the dataviz dataset'{source_dataset_qualified_name}'.",
                "inputs": [
                    {
                        "typeName": "dataviz_dataset",
                        "uniqueAttributes": {
                            "qualifiedName": source_dataset_qualified_name
                        }
                    }
                ],
                "outputs": [
                    {
                        "typeName": "dataviz_visual",
                        "uniqueAttributes": {
                            "qualifiedName": dataviz_visual_qualified_name
                        }
                    }
                ]
            }
        }
    }


def run_create_processes():
    """
    Main function to run the process of ingesting DataViz processes into Atlas.
    """
    
    dataviz_client = DataVizClient()    
    atlas_client = AtlasClient()

    # 1. Retrieve data from DataViz
    datasets = dataviz_client.get_datasets()
    visuals = dataviz_client.get_visuals()
    
    # 2. Process datasets to connect to a source DB
    for dataset in datasets:
        source_table_name = dataset.get('detail')
        current_connection_id = dataset.get('dc_id')
        
        connection_json = dataviz_client.get_connection_by_id(current_connection_id)
        connection_type = connection_json[0].get('type')

        # Skip if the connection type is an RDBMS, as it's not handled here
        if connection_type not in ["mysql", "postgresql", "rdbms"]:
            # Check for lineage in various table types
            table_type_list = ["iceberg_table", "spark_table", "hive_table"]
            for table_type in table_type_list:
                process_payload = generate_dataviz_process_payload(dataset, table_type, source_table_name)
                atlas_client.create_or_update_entity(process_payload)
            
    # 3. Process visuals to connect to a dataset
    for visual in visuals:
        process_payload = generate_dataviz_visual_process_payload(visual)
        atlas_client.create_or_update_entity(process_payload)
    
    return True    


if __name__ == "__main__":
    run_create_processes()