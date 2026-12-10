"""Fictional execution of the action and expression subset used by the pilot."""

import base64
import json
import re
from datetime import UTC, datetime, timedelta
from functools import lru_cache
from zoneinfo import ZoneInfo

import fastjsonschema


def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


@lru_cache
def validator(schema_text):
    return fastjsonschema.compile(json.loads(schema_text), use_default=False)


class ConnectorError(Exception):
    pass


class Terminated(Exception):
    pass


def text_xpath(record, query):
    """Evaluate the ASCII allow-list XPath used by the saved definition."""
    match = re.fullmatch(r'not\(translate\(string\(/value\),"([^"]+)",""\)\)', query)
    assert match is not None, query
    return not (set(record["value"]) - set(match[1]))


TOKENS = re.compile(r"\s*(?:('(?:[^']|'')*')|(\d+)|([A-Za-z_][A-Za-z_0-9]*)|(\?\[|\[|\]|\(|\)|,))")


@lru_cache
def expression(text):
    """Parse just the literal, call and indexed-access forms used in the saved WDL."""
    tokens = []
    end = 0
    for match in TOKENS.finditer(text):
        if match.start() != end:
            raise AssertionError(f"Unsupported WDL text near {text[end:]}")
        tokens.append(next(g for g in match.groups() if g is not None))
        end = match.end()
    if end != len(text):
        raise AssertionError(f"Unsupported WDL suffix {text[end:]}")
    pos = 0

    def read():
        nonlocal pos
        token = tokens[pos]
        pos += 1
        if token.startswith("'"):
            node = ("literal", token[1:-1].replace("''", "'"))
        elif token.isdigit():
            node = ("literal", int(token))
        elif token in ("true", "false", "null"):
            node = ("literal", {"true": True, "false": False, "null": None}[token])
        else:
            assert tokens[pos] == "(", text
            pos += 1
            args = []
            if tokens[pos] != ")":
                args.append(read())
                while tokens[pos] == ",":
                    pos += 1
                    args.append(read())
            assert tokens[pos] == ")", text
            pos += 1
            node = ("call", token, tuple(args))
        while pos < len(tokens) and tokens[pos] in ("?[", "["):
            optional = tokens[pos] == "?["
            pos += 1
            key = read()
            assert tokens[pos] == "]", text
            pos += 1
            node = ("access", node, key, optional)
        return node

    tree = read()
    assert pos == len(tokens), text
    return tree


class Run:
    def __init__(self, target, trigger, params):
        self.target, self.trigger, self.params = target, trigger, params
        self.outputs = {}
        self.variables = {}
        self.loops = {}
        self.context = []
        self.errors = []

    def evaluate(self, node):
        op = node[0]
        if op == "literal":
            return node[1]
        if op == "access":
            value, key = self.evaluate(node[1]), self.evaluate(node[2])
            if node[3] and (value is None or isinstance(value, dict) and key not in value):
                return None
            return value[key]
        name = node[1]
        if name == "if":
            condition, yes, no = node[2]
            return self.evaluate(yes if self.evaluate(condition) else no)
        args = [self.evaluate(a) for a in node[2]]
        funcs = {
            "parameters": self.params.__getitem__,
            "body": self.outputs.__getitem__,
            "outputs": self.outputs.__getitem__,
            "variables": self.variables.__getitem__,
            "triggerBody": lambda: self.trigger,
            "triggerOutputs": lambda: {"body": self.trigger, "body/value": self.trigger.get("value")},
            "int": int,
            "items": self.loops.__getitem__,
            "item": lambda: self.context[-1],
            "json": json.loads,
            "base64ToString": lambda s: base64.b64decode(s, validate=True).decode(),
            "concat": lambda *s: "".join(str(x) for x in s),
            "string": lambda v: v if isinstance(v, str) else compact(v),
            "addProperty": lambda record, key, value: {**record, key: value},
            "xml": lambda record: record,
            "xpath": text_xpath,
            "equals": lambda a, b: type(a) is type(b) and a == b,
            "and": lambda *s: all(s),
            "or": lambda *s: any(s),
            "not": lambda v: not v,
            "contains": lambda items, member: member in items,
            "empty": lambda v: v is None or v == "" or v == [] or v == {},
            "length": len,
            "first": lambda v: v[0],
            "last": lambda v: v[-1],
            "toLower": str.lower,
            "trim": str.strip,
            "skip": lambda value, count: value[count:],
            "take": lambda value, count: value[:count],
            "createArray": lambda *v: list(v),
            "coalesce": lambda *v: next((x for x in v if x is not None), None),
            "replace": str.replace,
            "convertTimeZone": lambda stamp, source, target, fmt: (
                datetime.fromisoformat(stamp)
                .astimezone(ZoneInfo({"E. Australia Standard Time": "Australia/Brisbane"}[target]))
                .strftime({"yyyy-MM-dd HH:mm": "%Y-%m-%d %H:%M"}[fmt])
                if source == "UTC"
                else None
            ),
            "addMinutes": lambda stamp, minutes, fmt: (
                datetime.fromisoformat(stamp) + timedelta(minutes=minutes)
            ).strftime({"yyyy-MM-ddTHH:mm:ssZ": "%Y-%m-%dT%H:%M:%SZ"}[fmt]),
            "lessOrEquals": lambda a, b: a <= b,
            "less": lambda a, b: a < b,
            "greater": lambda a, b: a > b,
            "add": lambda a, b: a + b,
            "startsWith": str.startswith,
            "split": str.split,
            "substring": lambda text, start: text[start:],
            "utcNow": lambda: "2026-11-27T00:00:00Z",
            "ticks": lambda stamp: (
                (datetime.fromisoformat(stamp) - datetime(1, 1, 1, tzinfo=UTC)).days * 864000000000
                + (datetime.fromisoformat(stamp) - datetime(1, 1, 1, tzinfo=UTC)).seconds * 10000000
            ),
            "union": lambda a, b: [json.loads(x) for x in dict.fromkeys(compact(k) for k in a + b)],
        }
        if name not in funcs:
            raise AssertionError(f"Unsupported WDL function {name}")
        return funcs[name](*args)

    def resolve(self, value):
        if isinstance(value, dict):
            return {k: self.resolve(v) for k, v in value.items()}
        if isinstance(value, list):
            return [self.resolve(v) for v in value]
        if isinstance(value, str) and value.startswith("@"):
            return self.evaluate(expression(value[1:]))
        return value

    def block(self, actions):
        pending = dict(actions)
        statuses = {}
        while pending:
            ready = [k for k, act in pending.items() if all(d in statuses for d in act.get("runAfter", {}))]
            assert ready, "Unresolved runAfter dependency"
            for name in ready:
                act = pending.pop(name)
                deps = act.get("runAfter", {})
                if not all(statuses[d] in allowed for d, allowed in deps.items()):
                    statuses[name] = "Skipped"
                    continue
                try:
                    self.outputs[name] = self.action(name, act)
                    statuses[name] = "Succeeded"
                except (
                    ConnectorError,
                    fastjsonschema.JsonSchemaException,
                    ValueError,
                    UnicodeError,
                    TypeError,
                ) as exc:
                    statuses[name] = "TimedOut" if isinstance(exc, LostReply) else "Failed"
                    self.errors.append([name, type(exc).__name__])
        for name, state in statuses.items():
            if state in ("Failed", "TimedOut") and not any(
                name in a.get("runAfter", {}) and state in a["runAfter"][name] and statuses[n] != "Skipped"
                for n, a in actions.items()
            ):
                raise ConnectorError("Unhandled action: " + name)

    def action(self, name, act):
        kind = act["type"]
        if kind == "OpenApiConnection":
            inp = act["inputs"]
            return self.target.connector(inp["host"]["operationId"], self.resolve(inp["parameters"]))
        if kind == "Terminate":
            raise Terminated(act["inputs"]["runError"]["code"])
        if kind == "Compose":
            return self.resolve(act["inputs"])
        if kind == "ParseJson":
            value = self.resolve(act["inputs"]["content"])
            return validator(compact(act["inputs"]["schema"]))(value)
        if kind == "InitializeVariable":
            for v in act["inputs"]["variables"]:
                self.variables[v["name"]] = self.resolve(v["value"])
            return None
        if kind == "SetVariable":
            self.variables[act["inputs"]["name"]] = self.resolve(act["inputs"]["value"])
            return None
        if kind == "Wait":
            interval = act["inputs"]["interval"]
            assert interval["unit"] == "Second" and interval["count"] >= 5, (
                "Low profile minimum postpone interval"
            )
            return None
        if kind == "Until":
            for _ in range(act["limit"]["count"]):
                self.block(act["actions"])
                if self.resolve(act["expression"]):
                    break
            return None
        if kind == "AppendToArrayVariable":
            self.variables[act["inputs"]["name"]].append(self.resolve(act["inputs"]["value"]))
            return None
        if kind == "If":
            branch = act if self.resolve(act["expression"]) else act.get("else", {})
            self.block(branch.get("actions", {}))
            return None
        if kind in ("Foreach", "Select", "Query"):
            arr = self.resolve(act["foreach"] if kind == "Foreach" else act["inputs"]["from"])
            result = []
            for item in arr:
                self.context.append(item)
                self.loops[name] = item
                try:
                    if kind == "Foreach":
                        self.block(act["actions"])
                    elif kind == "Select":
                        result.append(self.resolve(act["inputs"]["select"]))
                    elif self.resolve(act["inputs"]["where"]):
                        result.append(item)
                finally:
                    self.context.pop()
                    self.loops.pop(name)
            return result if kind != "Foreach" else None
        raise AssertionError("Unexpected action: " + kind)


class LostReply(ConnectorError):
    pass
