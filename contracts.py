"""Independent behavioral examples and reference transformations for Click options."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Contract:
    symbol: str
    purpose: str
    rules: str
    implementation: str
    examples: tuple
    invalid: tuple


CONTRACTS = (
    Contract("ByteSize", "Set a memory budget", "Accept ASCII unsigned integers followed by B, KiB or MiB. Units are mandatory and case-sensitive. Return integer bytes, including zero. Reject whitespace, signs and fractional amounts.",
        """match = re.fullmatch(r"([0-9]+)(B|KiB|MiB)", value)
if not match:
    raise ValueError
return int(match[1]) * {"B": 1, "KiB": 1024, "MiB": 1048576}[match[2]]""",
        (("0B", 0), ("2KiB", 2048), ("3MiB", 3145728)), ("4", "-1B", "1.5MiB", " 1B", "2KB")),
    Contract("PortSet", "Select ports for a local service", "Accept comma-separated ASCII decimal ports or inclusive ascending ranges in 1..65535. Return a sorted tuple of unique integers. Reject whitespace, empty entries and reversed ranges.",
        """ports = set()
for token in value.split(","):
    match = re.fullmatch(r"([0-9]+)(?:-([0-9]+))?", token)
    if not match:
        raise ValueError
    low = int(match[1])
    high = int(match[2] or match[1])
    if not 1 <= low <= high <= 65535:
        raise ValueError
    ports.update(range(low, high + 1))
return tuple(sorted(ports))""",
        (("1,65535",(1,65535)),("9,7-9,8",(7,8,9)),("2-2",(2,))), ("0","65536","4-2","1,","2, 3")),
    Contract("KeyValueMap", "Pass structured labels to a command", "Parse comma-separated key=value entries into a dictionary of strings. Keys must match [A-Za-z_][A-Za-z0-9_]* and be unique. Split only at the first equals sign. Preserve empty values and spaces in values. Reject malformed entries.",
        """result = {}
for entry in value.split(","):
    key, separator, item = entry.partition("=")
    if not separator or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", key) or key in result:
        raise ValueError
    result[key] = item
return result""",
        (("a=,B_2=x",{"a":"","B_2":"x"}),("k=a=b",{"k":"a=b"}),("k= a ",{"k":" a "})), ("x","a=1,a=2","1x=y","a=1,","=v")),
    Contract("DailyWindow", "Configure a daily service window", "Accept HH:MM-HH:MM using 24-hour time and exactly two ASCII digits per field. Return (start_minute, duration_minutes). Allow overnight windows. Reject equal endpoints or invalid clock times.",
        """match = re.fullmatch(r"([0-9]{2}):([0-9]{2})-([0-9]{2}):([0-9]{2})", value)
if not match:
    raise ValueError
h1, m1, h2, m2 = map(int, match.groups())
if max(h1, h2) > 23 or max(m1, m2) > 59:
    raise ValueError
start = h1 * 60 + m1
duration = (h2 * 60 + m2 - start) % 1440
if duration == 0:
    raise ValueError
return start, duration""",
        (("23:45-00:15",(1425,30)),("00:00-23:59",(0,1439)),("09:00-10:00",(540,60))), ("24:00-01:00","09:60-10:00","10:00-10:00","9:00-10:00")),
    Contract("OrderedMask", "Apply ordered capability overrides", "Parse a comma-separated sequence of +name and -name operations on an initially empty set. A name matches [a-z][a-z0-9_]*. Later operations override earlier ones. Removing an absent name is valid. Return a frozenset of enabled names.",
        """enabled = set()
for token in value.split(","):
    if not re.fullmatch(r"[+-][a-z][a-z0-9_]*", token):
        raise ValueError
    if token[0] == "+":
        enabled.add(token[1:])
    else:
        enabled.discard(token[1:])
return frozenset(enabled)""",
        (("+read,-read,+write",frozenset(["write"])),("-x,+x",frozenset(["x"])),("-gone",frozenset())), ("read","+A","+x,","+"," +read")),
)
