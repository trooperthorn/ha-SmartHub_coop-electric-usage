# Decisions

Dated decisions with the alternative rejected and why.

## 2026-12-07, the reauth flow keeps `async_update_reload_and_abort`

The staleness scanner's `update-listener-plus-reload` rule flags the call in
`async_step_reauth_confirm` (`config_flow.py`). Since core 2026.6, an update
listener on a config entry together with a reloading method in its config flow
is deprecated, because the entry can reload twice (developer blog 2026-05-07).
Core 2026.12.0 reports `ConfigFlow.async_update_reload_and_abort` only when
the entry has an update listener (`homeassistant/config_entries.py`), and this
integration registers none: it has no options flow and never calls
`add_update_listener`. The call stores the new password and reloads the entry
once, which is what reauthentication needs, so the hit is a false positive and
the code stays as it is.

Rejected: `async_update_and_abort`, which updates the entry without reloading
it. With no update listener, nothing would reload the entry, and the running
client would keep the password the portal rejected.
