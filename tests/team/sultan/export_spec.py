"""Export the tested FastAPI contract and reviewed fixture-domain boundaries."""

import json
from copy import deepcopy
from pathlib import Path

from app.core.config import settings
from app.main import app

HERE = Path(__file__).parent
PREFIX = "/api/v1"
OPERATIONS = {
    "/loans": ("post",),
    "/loans/{loan_id}": ("get",),
    "/loans/{loan_id}/return": ("post",),
}
spec = deepcopy(app.openapi())
spec["paths"] = {
    PREFIX + path: {method: spec["paths"][PREFIX + path][method] for method in methods}
    for path, methods in OPERATIONS.items()
}
# Resource identifiers are positive sequence-backed keys in the pinned database.
# Keep the domain annotation separate from FastAPI's enforced integer schema.
schemas = spec["components"]["schemas"]
for field in schemas["LoanCreate"]["properties"].values():
    field["x-resource-domain"] = {"minimum": 1}
for path in ("/loans/{loan_id}", "/loans/{loan_id}/return"):
    for operation in spec["paths"][PREFIX + path].values():
        operation["parameters"][0]["schema"]["x-resource-domain"] = {"minimum": 1}
schemas["Problem"] = {
    "type": "object",
    "required": ["type", "title", "status", "detail", "instance", "code"],
    "properties": {
        name: {"type": "integer" if name == "status" else "string"}
        for name in ("type", "title", "status", "detail", "instance", "code")
    }
    | {"errors": {"type": "array", "items": {"type": "object"}}},
}
error_contract = {
    ("/loans", "post"): {
        401: "Missing or invalid authentication",
        403: "Delegation forbidden or membership expired",
        404: "Book or member does not exist",
        409: "Unavailable copy or reservation priority conflict",
        422: "Validation, overdue loan, unpaid fine or loan limit",
    },
    ("/loans/{loan_id}", "get"): {
        401: "Missing or invalid authentication",
        403: "Loan belongs to another member",
        404: "Loan does not exist",
        422: "Invalid path ID",
    },
    ("/loans/{loan_id}/return", "post"): {
        401: "Missing or invalid authentication",
        403: "Actor cannot return another member's loan",
        404: "Loan does not exist",
        422: "Invalid path ID or already returned",
    },
}
for (path, method), errors in error_contract.items():
    responses = spec["paths"][PREFIX + path][method]["responses"]
    for status, description in errors.items():
        responses[str(status)] = {
            "description": description,
            "content": {
                "application/problem+json": {"schema": {"$ref": "#/components/schemas/Problem"}}
            },
        }

used_schemas = set()


def collect_refs(value):
    if isinstance(value, dict):
        ref = value.get("$ref", "")
        if ref.startswith("#/components/schemas/"):
            name = ref.rsplit("/", 1)[1]
            if name not in used_schemas:
                used_schemas.add(name)
                collect_refs(schemas[name])
        for item in value.values():
            collect_refs(item)
    elif isinstance(value, list):
        for item in value:
            collect_refs(item)


collect_refs(spec["paths"])
spec["components"]["schemas"] = {
    name: schema for name, schema in schemas.items() if name in used_schemas
}
spec["x-fixture-boundaries"] = {
    "active_count": {"exclusiveMaximum": settings.max_active_loans, "type": "integer"},
    "membership_days_remaining": {"minimum": 0, "type": "integer"},
    "return_days_late": {"minimum": 1, "type": "integer"},
}
for name, value in {"baseline": spec, "changed": deepcopy(spec)}.items():
    if name == "changed":
        value["x-fixture-boundaries"]["active_count"]["exclusiveMaximum"] = 3
        value["x-fixture-boundaries"]["membership_days_remaining"]["minimum"] = 2
    (HERE / f"openapi-{name}.json").write_text(json.dumps(value, indent=2) + "\n")
