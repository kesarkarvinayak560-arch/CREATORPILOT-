# End-to-end

`smoke.py` calls the main endpoints of a running stack and fails on the first
error. Start the stack (`docker compose --profile api --profile web up -d`),
then run it. Browser-level checks of the frontend screens can be added here
with Playwright when the UI stabilises.
