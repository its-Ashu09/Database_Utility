from app.schemas.schema_ir import ColumnDef, SchemaIR

PG_TYPE_MAP = {
    "uuid": "UUID",
    "varchar": "VARCHAR",
    "text": "TEXT",
    "integer": "INTEGER",
    "bigint": "BIGINT",
    "decimal": "NUMERIC(12, 2)",
    "boolean": "BOOLEAN",
    "timestamp": "TIMESTAMPTZ",
    "json": "JSONB",
}

MYSQL_TYPE_MAP = {
    "uuid": "CHAR(36)",
    "varchar": "VARCHAR",
    "text": "TEXT",
    "integer": "INT",
    "bigint": "BIGINT",
    "decimal": "DECIMAL(12, 2)",
    "boolean": "TINYINT(1)",
    "timestamp": "TIMESTAMP",
    "json": "JSON",
}


def _format_column(col: ColumnDef, target_db: str) -> str:
    type_map = PG_TYPE_MAP if target_db == "postgresql" else MYSQL_TYPE_MAP
    sql_type = type_map[col.data_type]
    if col.data_type == "varchar":
        sql_type = f"VARCHAR({col.length or 255})"

    parts = [f"  {col.name} {sql_type}"]
    if col.primary_key:
        parts.append("PRIMARY KEY")
    if not col.nullable and not col.primary_key:
        parts.append("NOT NULL")
    if col.unique and not col.primary_key:
        parts.append("UNIQUE")
    if col.default is not None:
        parts.append(f"DEFAULT {col.default}")

    return " ".join(parts)


def compile_schema_to_sql(schema: SchemaIR, target_db: str = "postgresql") -> str:
    """Deterministically compile Canonical SchemaIR into PostgreSQL or MySQL DDL."""
    statements: list[str] = []

    for table in schema.tables:
        lines = [_format_column(col, target_db) for col in table.columns]
        for col in table.columns:
            if col.references:
                lines.append(
                    f"  FOREIGN KEY ({col.name}) REFERENCES {col.references.table}({col.references.column})"
                )

        body = ",\n".join(lines)
        statements.append(f"CREATE TABLE {table.name} (\n{body}\n);")

    return "\n\n".join(statements)
