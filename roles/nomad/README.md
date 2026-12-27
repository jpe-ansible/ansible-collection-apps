# nomad

Deploys [Project NOMAD](https://github.com/Crosstalk-Solutions/project-nomad),
the offline library: Kiwix serves the archives, Kolibri serves the Khan Academy
courses, and the admin page installs and refreshes both.

The role renders NOMAD's own `install/management_compose.yaml` for a pinned
release, starts it, and then configures it over its HTTP API.

## What the role changes about the upstream compose file

- **The admin port is published without a bind address.** The container's
  externally visible URL comes from the required `nomad_public_url` variable.
- **The log viewer is published on the loopback address only**, so nobody
  reaches it from outside the guest. It still answers on the guest, which is
  what the admin page's own link to it needs.
- **The AI part is absent.** NOMAD installs its model service from its own
  Supply Depot at run time, and that service mounts the Docker socket and reads
  the guest's whole root filesystem. A guest whose job is to serve an offline
  library does not run it, so nothing here installs it.

Who may reach the guest is decided by the guest firewall in infrastructure
code, not by this role. NOMAD itself publishes the app ports (Kiwix 8090,
Kolibri 8310 and 8311) on every address when it installs an app, so a bind here
could never protect them.

## Prerequisites

- `nomad_data_dir` is a mount point of its own. The role refuses to start when
  it is not: the archives run to hundreds of gigabytes and would otherwise fill
  the guest's root disk and take the database down with it.
- Set `nomad_public_url` to the URL readers use to reach the NOMAD admin page.
- Install the Information Library (Kiwix) app once in NOMAD's Supply Depot
  before running this role. The install API rejects an already installed or
  currently installing service, so the role cannot install it idempotently.
- The three passwords NOMAD needs, which it will not start without and which
  have no default: `nomad_app_key` (at least 16 characters),
  `nomad_db_password` and `nomad_db_root_password`.

## Usage

```yaml
- hosts: all
  roles:
    - role: jacobpevans.apps.nomad
      nomad_public_url: "{{ vault_nomad_public_url }}"
      nomad_app_key: "{{ vault_nomad_app_key }}"
      nomad_db_password: "{{ vault_nomad_db_password }}"
      nomad_db_root_password: "{{ vault_nomad_db_root_password }}"
```

A dry run writes nothing. It reports the settings it would change and the
archives it would fetch, and skips the API steps altogether while the stack is
not deployed yet.

## Variables

| Variable | Default | Description |
| --- | --- | --- |
| `nomad_version` | `1.36.1` | The Project NOMAD release whose upstream compose file this role follows |
| `nomad_data_dir` | `/opt/project-nomad` | Archives, database and cache; must be a mount point |
| `nomad_public_url` | — | **Required.** URL readers use to reach the admin page |
| `nomad_web_port` | `8080` | Port the admin page is published on |
| `nomad_url` | derived | Loopback URL the role uses for its own API calls |
| `nomad_log_port` | `9999` | Port the log viewer is published on, loopback only |
| `nomad_content_auto_update` | `true` | Whether NOMAD refreshes the archives by itself |
| `nomad_content_window_start` | `02:00` | Hour the refresh window opens, HH:MM |
| `nomad_content_window_end` | `05:00` | Hour the refresh window closes, HH:MM |
| `nomad_content_max_bytes_per_window` | `0` | Most new bytes per window, or `0` for no limit |
| `nomad_archives` | nine English archives | Archives to keep, matched by file name and searched by title |

## Content updates

`contentAutoUpdate.*` decides whether NOMAD refreshes the archives it keeps, in
which window, and how many new bytes it may start per window. The role writes
those four settings and reads each one straight back, failing when NOMAD answers
with something other than what it asked for: the project documents its web
pages, not this API.

The per-window cap has to be `0` or larger than the biggest declared archive.
NOMAD never auto-starts a download bigger than the whole cap — it reports it as
oversized and leaves it — so a cap below the biggest archive keeps that archive
out of every window for good. The role checks this against the sizes NOMAD's own
catalogue reports.

## Archives

`nomad_archives` declares each archive's file-name stem and a title query.
NOMAD's catalogue search uses the title query; the role selects the result whose
file name is `<name>_<YYYY-MM>.zim`, regardless of its random catalogue UUID.
An archive already held by the Information Library or already downloading is
left alone. A name in neither the library nor the catalogue fails the run.
