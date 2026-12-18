# Copyright 2023 ACSONE SA/NV
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
import warnings
from uuid import uuid4

from odoo.fields import Domain
from odoo.tools import SQL, Query

from .fields import GeoField
from .geo_operators import GeoOperator  # noqa: F401  (deprecated re-export)

GEO_OPERATORS = {
    "geo_greater": SQL(">"),
    "geo_lesser": SQL("<"),
    "geo_equal": SQL("="),
    "geo_touch": SQL("ST_Touches"),
    "geo_within": SQL("ST_Within"),
    "geo_contains": SQL("ST_Contains"),
    "geo_intersect": SQL("ST_Intersects"),
}


def __getattr__(name):
    """Deprecated alias ``GEO_SQL_OPERATORS``, kept for backward compatibility."""
    if name == "GEO_SQL_OPERATORS":
        warnings.warn(
            "GEO_SQL_OPERATORS is deprecated, use GEO_OPERATORS",
            DeprecationWarning,
            stacklevel=2,
        )
        return GEO_OPERATORS
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def get_geo_func(current_operator, operator, left, value, params, table):
    """Deprecated: return the raw SQL of ``operator`` built by the
    ``GeoOperator`` ``current_operator``. The geo operators are compiled through
    ``operator_optimization`` now. Kept for backward compatibility only, it will
    be removed in a future version.
    """
    warnings.warn(
        "get_geo_func is deprecated, the geo operators are compiled through "
        "operator_optimization (see base_geoengine/domains.py)",
        DeprecationWarning,
        stacklevel=2,
    )
    if operator not in GEO_OPERATORS:
        raise NotImplementedError(f"The operator {operator} is not supported")
    method = getattr(current_operator, f"get_{operator}_sql")
    return method(table, left, value, params)


def where_calc(model, domain, active_test=True, alias=None):
    """Build an aliased query on ``model`` for ``domain``.

    It mirrors ``BaseModel._search``: besides ``active_test`` filtering, it also
    applies access rights and record rules (``ir.rule``) to the resulting
    query. This matters for the indirect geo-operators, whose spatial
    sub-query is built here: without it, the sub-query would match related
    records the user is not allowed to read (row-level security bypass).
    """
    domain = Domain(domain)
    if (
        model._active_name
        and active_test
        and model.env.context.get("active_test", True)
        and not any(
            c.field_expr == model._active_name for c in domain.iter_conditions()
        )
    ):
        domain &= Domain(model._active_name, "=", True)
    alias = alias or model._table
    query = Query(model.env, alias, SQL.identifier(model._table))
    domain = domain.optimize_full(model)
    if not domain.is_true():
        query.add_where(domain._to_sql(model, alias, query))
    # Apply access rights and record rules, like BaseModel._search does.
    # Skipped for the superuser (env.su), exactly as in core.
    if not model.env.su:
        model.browse().check_access("read")
        model_sudo = model.sudo().with_context(active_test=False)
        security = model.env["ir.rule"]._compute_domain(model._name, "read")
        security = security.optimize_full(model_sudo)
        if not security.is_true():
            query.add_where(security._to_sql(model_sudo, alias, query))
    return query


def spatial_condition_sql(model, alias, field_expr, operator, value):
    """Return the SQL of a geo operator condition on ``model`` (``alias``)."""
    field = model._fields[field_expr]
    if not isinstance(field, GeoField):
        # Invalid domain operands follow the ORM's ValueError convention.
        raise ValueError(f"{field_expr} is not a spatial field")  # noqa: TRY004
    model._check_field_access(field, "read")
    left = SQL.identifier(alias, field_expr, to_flush=field)
    sql_operator = GEO_OPERATORS[operator]

    def compare(right):
        if operator in ("geo_greater", "geo_lesser"):
            return SQL("ST_Area(%s) %s ST_Area(%s)", left, sql_operator, right)
        if operator == "geo_equal":
            return SQL("%s = %s", left, right)
        return SQL("%s(%s, %s)", sql_operator, left, right)

    if isinstance(value, dict):
        # Indirect geo operator such as
        # ('the_geom', 'geo_intersect', {'res.zip.the_geom': [('id', 'in', ids)]})
        if not value:
            raise ValueError(
                f"Missing geo reference for {field_expr!r}: expected "
                f"{{'<model>.<geo field>': <domain>}}"
            )
        conditions = []
        for key, domain in value.items():
            related_name, _sep, related_field = (
                key.rpartition(".") if isinstance(key, str) else ("", "", "")
            )
            if related_name not in model.env or not isinstance(
                model.env[related_name]._fields.get(related_field), GeoField
            ):
                raise ValueError(
                    f"Invalid geo reference {key!r}: expected '<model>.<geo field>'"
                )
            related = model.env[related_name]
            related._check_field_access(related._fields[related_field], "read")
            related_alias = "geo_" + uuid4().hex
            query = where_calc(related, domain, alias=related_alias)
            right = SQL.identifier(
                related_alias, related_field, to_flush=related._fields[related_field]
            )
            query.add_where(compare(right))
            conditions.append(SQL("EXISTS(%s)", query.subselect(SQL("1"))))
        return SQL(" AND ").join(conditions)
    if operator in ("geo_greater", "geo_lesser") and isinstance(value, int | float):
        return SQL("ST_Area(%s) %s %s", left, sql_operator, value)
    shape = field.entry_to_shape(value, same_type=False)
    return compare(SQL("ST_GeomFromText(%s, %s)", shape.wkt, field.srid))
