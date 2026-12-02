# Pass structured labels to a command

Expose a new click.KeyValueMap() parameter type. Parse comma-separated key=value entries into a dictionary of strings. Keys must match [A-Za-z_][A-Za-z0-9_]* and be unique. Split only at the first equals sign. Preserve empty values and spaces in values. Reject malformed entries. Invalid input must produce a normal Click usage error identifying the option. Preserve all existing behavior.
