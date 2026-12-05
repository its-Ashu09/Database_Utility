from app.schemas.schema_ir import SchemaIR
from app.services.sql_compiler import _format_column, compile_schema_to_sql


def compile_schema_diff(
    old_schema: SchemaIR,
    new_schema: SchemaIR,
    target_db: str = "postgresql",
) -> str:
    """Deterministically generate migration SQL (CREATE / DROP / ALTER TABLE) between two versions."""
    statements: list[str] = []

    old_tables = {t.name: t for t in old_schema.tables}
    new_tables = {t.name: t for t in new_schema.tables}

    # Dropped tables
    for table_name in old_tables:
        if table_name not in new_tables:
            statements.append(f"DROP TABLE IF EXISTS {table_name};")

    # Added tables
    added_tables = [t for name, t in new_tables.items() if name not in old_tables]
    if added_tables:
        statements.append(compile_schema_to_sql(SchemaIR(tables=added_tables), target_db))

    # Altered tables
    for table_name, new_table in new_tables.items():
        if table_name not in old_tables:
            continue
        old_cols = {c.name: c for c in old_tables[table_name].columns}
        new_cols = {c.name: c for c in new_table.columns}

        for col_name in old_cols:
            if col_name not in new_cols:
                statements.append(f"ALTER TABLE {table_name} DROP COLUMN {col_name};")

        for col_name, col in new_cols.items():
            if col_name not in old_cols:
                col_def = _format_column(col, target_db).strip()
                statements.append(f"ALTER TABLE {table_name} ADD COLUMN {col_def};")

    return "\n\n".join(statements) if statements else "-- No schema changes detected."
