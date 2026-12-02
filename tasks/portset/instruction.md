# Select ports for a local service

Expose a new click.PortSet() parameter type. Accept comma-separated ASCII decimal ports or inclusive ascending ranges in 1..65535. Return a sorted tuple of unique integers. Reject whitespace, empty entries and reversed ranges. Invalid input must produce a normal Click usage error identifying the option. Preserve all existing behavior.
