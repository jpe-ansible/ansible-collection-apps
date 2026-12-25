# glance

Installs the Glance dashboard as a checksum-verified release binary and runs it
under systemd, rendering its configuration and service pages from the shared
dashboard catalog.

## Requirements

- `ansible-core >= 2.21.0`.
- `jacobpevans.apps.dashboard_catalog` (included by this role).
- Service port entries expected by the role defaults (`glance_port` and
  `glance_metrics_port`).

## Usage

```yaml
- hosts: all
  roles:
    - role: jacobpevans.apps.glance
```

## Variables

See [meta/argument_specs.yml](meta/argument_specs.yml) and
[defaults/main.yml](defaults/main.yml) for all role variables and defaults.
