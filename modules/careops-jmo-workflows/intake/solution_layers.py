"""Offline Power Platform Solution Layers audit and publisher prefix policy."""

PUBLIC_PUBLISHER_PREFIX = "careops"
PRIVATE_PUBLISHER_PREFIX = "chhhs"
LEGACY_RETAINED_PREFIXES = frozenset({"jmow"})
_ENVIRONMENTS = frozenset({"dev", "managed-test", "prod"})


def validate_publisher_prefix(
    schema_name: str,
    *,
    scope: str = "public",
    allow_legacy: bool = False,
) -> dict:
    """Validate that a component schemaName uses the approved publisher prefix for its scope."""
    if scope not in ("public", "private"):
        raise ValueError(f"Unsupported scope {scope!r}.")
    prefix, sep, _ = (schema_name or "").partition("_")
    prefix = prefix.casefold() if sep else ""
    if not prefix:
        return {"valid": False, "prefix": "", "scope": scope, "reason": "Missing publisher prefix"}

    allowed = {PUBLIC_PUBLISHER_PREFIX}
    if scope == "private":
        allowed.add(PRIVATE_PUBLISHER_PREFIX)
    if allow_legacy:
        allowed |= LEGACY_RETAINED_PREFIXES

    if prefix not in allowed:
        return {
            "valid": False,
            "prefix": prefix,
            "scope": scope,
            "reason": f"Prefix {prefix!r} is not allowed in {scope} scope (expected {sorted(allowed)})",
        }
    return {"valid": True, "prefix": prefix, "scope": scope, "reason": "ok"}


def audit_solution_layers(components: list[dict], *, environment: str) -> dict:
    """Audit solution layers for unmanaged customizations and unapproved publisher prefixes."""
    if environment not in _ENVIRONMENTS:
        raise ValueError(f"Unsupported environment {environment!r}.")

    blocking: list[dict] = []
    remediation: list[str] = []
    dev_unmanaged: list[dict] = []

    for comp in components:
        comp_type = comp["componentType"]
        schema_name = comp["schemaName"]
        comp_id = comp["componentId"]
        layers = comp.get("layers", [])

        has_managed = any(layer.get("managed") for layer in layers)
        for layer in layers:
            managed = bool(layer.get("managed"))
            is_active = bool(layer.get("isActive"))
            prefix = (layer.get("publisherPrefix") or "").casefold()

            if not managed:
                if environment == "dev":
                    dev_unmanaged.append(
                        {"schemaName": schema_name, "componentType": comp_type, "solutionName": layer.get("solutionName")}
                    )
                else:
                    reason = (
                        "Active unmanaged layer shadowing managed base"
                        if (is_active and has_managed)
                        else "Unmanaged layer not permitted outside dev"
                    )
                    blocking.append(
                        {
                            "schemaName": schema_name,
                            "componentType": comp_type,
                            "componentId": comp_id,
                            "solutionName": layer.get("solutionName"),
                            "reason": reason,
                        }
                    )
                    if is_active and has_managed:
                        remediation.append(
                            f"pac solution delete-active-customization --component-id {comp_id} --component-type {comp_type}"
                        )
            elif prefix not in {PUBLIC_PUBLISHER_PREFIX, PRIVATE_PUBLISHER_PREFIX}:
                blocking.append(
                    {
                        "schemaName": schema_name,
                        "componentType": comp_type,
                        "componentId": comp_id,
                        "solutionName": layer.get("solutionName"),
                        "reason": f"Unapproved managed publisher prefix {prefix!r}",
                    }
                )

    return {
        "status": "clean" if not blocking else "blocked",
        "environment": environment,
        "blockingViolations": blocking,
        "remediationCommands": remediation,
        "devUnmanaged": dev_unmanaged,
    }
