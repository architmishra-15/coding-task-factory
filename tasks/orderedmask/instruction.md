# Apply ordered capability overrides

Expose a new click.OrderedMask() parameter type. Parse a comma-separated sequence of +name and -name operations on an initially empty set. A name matches [a-z][a-z0-9_]*. Later operations override earlier ones. Removing an absent name is valid. Return a frozenset of enabled names. Invalid input must produce a normal Click usage error identifying the option. Preserve all existing behavior.
