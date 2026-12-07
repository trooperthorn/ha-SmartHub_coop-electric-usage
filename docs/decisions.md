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

## 2026-12-07, the HACS action still ignores `brands`

The Marketplace catalog wants hassfest and the HACS action to pass with no
`ignore` (contributors docs, `marketplace/guides/catalog.md`). The HACS
`brands` check passes when the integration ships
`custom_components/ha_electric_usage_downloader/brand/icon.png`, or when the
domain is listed in `home-assistant/brands`. Neither is true, and the icon is
artwork for the owner to supply, so the ignore stays until a 256 by 256 pixel
`brand/icon.png` lands, with an optional 512 by 512 `icon@2x.png`. A missing
icon does not block installs: the Marketplace's install-time checks
(`marketplace/reference/validation.md`) have no brand check.

The `license` ignore on branches other than `main` is gone. That check reads
the repository's license through the GitHub API, which reports MIT whichever
branch runs it, and `license` is not among the checks the docs let a
repository skip.

Rejected: drawing a placeholder icon, which the Marketplace would show as the
face of the integration.
