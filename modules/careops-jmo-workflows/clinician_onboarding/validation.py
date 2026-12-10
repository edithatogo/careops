"""Text validation for the SharePoint-backed workflow definitions."""

from string import ascii_letters, ascii_lowercase, ascii_uppercase, digits

ALNUM = ascii_letters + digits
LOWER_ALNUM = ascii_lowercase + digits


def parse_json_schema(schema):
    """Keep structural validation where connector-backed Parse JSON supports it."""
    if isinstance(schema, list):
        return [parse_json_schema(value) for value in schema]
    if isinstance(schema, dict):
        return {key: parse_json_schema(value) for key, value in schema.items() if key != "pattern"}
    return schema


def all_of(*tests):
    return "and(" + ",".join(tests) + ")"


def only_chars(value, alphabet):
    # JSON-to-XML keeps record data out of the XPath expression.
    element = f"xml(addProperty(json('{{}}'),'value',{value}))"
    return f"""xpath({element},'not(translate(string(/value),"{alphabet}",""))')"""


def length_between(value, minimum, maximum):
    return all_of(f"lessOrEquals({minimum},length({value}))", f"lessOrEquals(length({value}),{maximum})")


def reference(value, first=ALNUM, allowed=ALNUM + "-", minimum=1, maximum=48):
    return all_of(
        length_between(value, minimum, maximum),
        f"contains('{first}',take({value},1))",
        only_chars(value, allowed),
    )


def token(value):
    return reference(value, LOWER_ALNUM, LOWER_ALNUM + "-", maximum=40)


def email(value):
    parts = f"split({value},'@')"
    local, host = f"first({parts})", f"last({parts})"
    return all_of(
        f"equals(length({parts}),2)",
        length_between(local, 1, 100),
        only_chars(local, LOWER_ALNUM + "._+-"),
        length_between(host, 1, 100),
        only_chars(host, LOWER_ALNUM + ".-"),
    )


def site(value):
    remainder = f"skip({value},8)"
    host = f"first(split({remainder},'/'))"
    path = f"skip({remainder},length({host}))"
    return all_of(
        f"startsWith({value},'https://')",
        f"not(empty({host}))",
        only_chars(host, ALNUM + ".-"),
        f"or(empty({path}),and(lessOrEquals(2,length({path})),{only_chars(path, ALNUM + '_/-')}))",
    )


def guid(value):
    return all_of(
        f"equals(length({value}),36)",
        f"equals(length(split({value},'-')),5)",
        *(f"equals(take(skip({value},{offset}),1),'-')" for offset in (8, 13, 18, 23)),
        only_chars(value, digits + "abcdef-"),
    )


def utc(value):
    numbers = f"replace(replace(replace(replace({value},'-',''),'T',''),':',''),'Z','')"
    separators = ((4, "-"), (7, "-"), (10, "T"), (13, ":"), (16, ":"), (19, "Z"))
    return all_of(
        f"equals(length({value}),20)",
        *(f"equals(take(skip({value},{offset}),1),'{char}')" for offset, char in separators),
        f"equals(length({numbers}),14)",
        only_chars(numbers, digits),
    )


def pdf_version(value):
    parts = f"split({value},'.')"
    major, minor = f"first({parts})", f"last({parts})"
    return all_of(
        f"equals(length({parts}),2)",
        length_between(major, 1, 9),
        f"contains('123456789',take({major},1))",
        only_chars(major, digits),
        length_between(minor, 1, 9),
        only_chars(minor, digits),
    )
