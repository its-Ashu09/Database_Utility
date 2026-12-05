from pydantic import BaseModel

from app.schemas.schema_ir import SchemaIR


class ValidationResult(BaseModel):
    valid: bool
    errors: list[str]
    warnings: list[str]


def validate_schema(schema: SchemaIR) -> ValidationResult:
    """Deterministically validate table names, column names, and foreign keys."""
    errors: list[str] = []
    warnings: list[str] = []

    if not schema.tables:
        errors.append("Schema must contain at least one table.")
        return ValidationResult(valid=False, errors=errors, warnings=warnings)

    table_columns: dict[str, set[str]] = {}
    for table in schema.tables:
        if table.name in table_columns:
            errors.append(f"Duplicate table name: '{table.name}'.")
            continue

        if not table.columns:
            errors.append(f"Table '{table.name}' has no columns.")
            table_columns[table.name] = set()
            continue

        col_names: set[str] = set()
        has_pk = False
        for col in table.columns:
            if col.name in col_names:
                errors.append(f"Duplicate column '{col.name}' in table '{table.name}'.")
            col_names.add(col.name)
            if col.primary_key:
                has_pk = True

        if not has_pk:
            warnings.append(f"Table '{table.name}' has no primary key.")

        table_columns[table.name] = col_names

    for table in schema.tables:
        for col in table.columns:
            if col.references:
                ref_table = col.references.table
                ref_col = col.references.column
                if ref_table not in table_columns:
                    errors.append(
                        f"Foreign key '{table.name}.{col.name}' references missing table '{ref_table}'."
                    )
                elif ref_col not in table_columns[ref_table]:
                    errors.append(
                        f"Foreign key '{table.name}.{col.name}' references missing column '{ref_table}.{ref_col}'."
                    )

    return ValidationResult(valid=len(errors) == 0, errors=errors, warnings=warnings)
