### A tool for ingesting DataViz metadata into Apache Atlas

This project provides a set of scripts to create, update, and manage DataViz metadata as entities within an Apache Atlas instance. It establishes lineage by connecting DataViz datasets and visuals to their source data tables.

---

## Quickstart

To get up and running, follow these steps:

1.  **Install dependencies:**

    ```bash
    pip install -r requirements.txt
    ```

2.  **Configure environment variables**

    Rename `.env.example` to `.env` and fill in the necessary configuration details. You may need to add additional settings depending on your cluster's specific configuration.

    -   `DATAVIZ_API_KEY`
    -   `ATLAS_USERNAME`
    -   `ATLAS_PASSWORD`
    -   `ATLAS_BASE_URL`
    -   `DATAVIZ_BASE_URL`
    -   `ATLAS_NAMESPACE_NAME`

    ***A note on the `ATLAS_NAMESPACE_NAME`:*** This value is used to create unique qualified names for all entities. You can find it in your Atlas configuration file, typically at `/etc/atlas/config/atlas-application-properties`, under the `atlas.metadata.namespace` property. Verify that this name matches the trailing string of an entity's qualified name in Atlas (e.g., if a qualified name is `my_entity@cm`, the namespace is `cm`).

---

## How to Use the Scripts

This section explains the main workflows for using the tool. All commands should be run from the project's home directory.

### Initial Setup (One-Time)

This step creates the custom entity types (`dataviz_visual`, `dataviz_dataset`, etc.) in Atlas. You only need to run this once.

```bash
python -m scripts.create_types
```

### Ingesting DataViz Metadata

Use these scripts to pull metadata from DataViz and create the corresponding entities and lineage in Atlas. These are the primary scripts you'll want to run regularly.

- Ingest entities: Creates entities for all DataViz workspaces, connections, datasets, and visuals.
```bash
python -m scripts.ingest_entities
```
- Create lineage processes: Links datasets to their source tables and visuals to their datasets, creating the lineage graphs in Atlas.
```bash
python -m scripts.create_processes
```

***Note:*** The lineage functionality currently only supports hive_table, iceberg_table, and spark_table in Atlas. Sometimes a hive_table in Atlas will be connected to using an Impala connection in CDV; this lineage will still appear, showing the link between the CDV Impala dataset and hive_table in Atlas. For Iceberg tables, the matches are done by scanning through the tables and checking if a qualified name exists that matches the info in the CDV dataset. The Iceberg and Impala tables are a little more convoluted and may require further testing in the client environment.

### Maintenance and Housekeeping
These scripts are useful for keeping your Atlas instance in sync with DataViz.

- Check for unused entities: This script compares entity IDs between DataViz and Atlas. If it finds entities in Atlas that no longer exist in DataViz, it will delete them from Atlas. It also identifies entities that exist in DataViz but not in Atlas, indicating they need to be ingested.
  ```bash
  python -m scripts.update_entities
  ```
***Note:*** This script only compares connection, dataset, workspace, and visual entities. process and visuals_process are yet to be implemented.
- Delete viztoatlas entities: This script deletes all entities for the type you specify. It will ask for confirmation before running.
```bash
python -m scripts.delete_entities
```
Delete all viztoatlas types: This script permanently deletes all the custom types and all associated entities created during the initial setup. ***NOTE: This is a destructive action and should be used with extreme caution.***

```bash
python -m scripts.delete_types
```