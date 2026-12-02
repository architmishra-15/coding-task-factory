# Set a memory budget

Expose a new click.ByteSize() parameter type. Accept ASCII unsigned integers followed by B, KiB or MiB. Units are mandatory and case-sensitive. Return integer bytes, including zero. Reject whitespace, signs and fractional amounts. Invalid input must produce a normal Click usage error identifying the option. Preserve all existing behavior.
