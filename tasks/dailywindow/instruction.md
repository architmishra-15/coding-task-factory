# Configure a daily service window

Expose a new click.DailyWindow() parameter type. Accept HH:MM-HH:MM using 24-hour time and exactly two ASCII digits per field. Return (start_minute, duration_minutes). Allow overnight windows. Reject equal endpoints or invalid clock times. Invalid input must produce a normal Click usage error identifying the option. Preserve all existing behavior.
