from utils import app_logging
from etl.utils import replicate_to_db

logger = app_logging.logger(__name__)


def exec_replicate_to_db(
        target: str,
        database_name: str,
        target_table_name: str,
        delete_conditions: str,
        pattern: str,
):
    error_occurred = False
    if pattern is not None:
        start, end = map(int, pattern.split('-'))
        for table_partition in range(start, end + 1):
            try:
                current_target_table_name = target_table_name.replace('$', str(table_partition))
                current_delete_conditions = (delete_conditions or '').replace('$', str(table_partition))
                replicate_to_db(
                    target=target,
                    database_name=database_name,
                    target_table_name=current_target_table_name,
                    delete_conditions=current_delete_conditions,
                )
                logger.info(f"Successfully processed {current_target_table_name} "
                            f"with conditions {current_delete_conditions}.")
            except Exception as e:
                if "Code: 60." in str(e):
                    logger.warning(f"Table {current_target_table_name} does not exist. Skipping.")
                elif "does not exist" in str(e):
                    logger.warning(f"Table {current_target_table_name} does not exist. Skipping.")
                elif "No files Found on" in str(e):
                    logger.warning(f"No files found on {current_target_table_name}. Skipping.")
                else:
                    logger.error(f"Error processing {current_target_table_name}:"
                                 f" {e}")
                    error_occurred = True
                continue
    else:
        replicate_to_db(
            target=target,
            database_name=database_name,
            target_table_name=target_table_name,
            delete_conditions=delete_conditions,
        )
        logger.info(f"Successfully processed {target_table_name} with conditions {delete_conditions}.")
    if error_occurred:
        raise Exception("One or more errors occurred during the processing.")
