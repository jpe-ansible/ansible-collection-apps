# wall

Fetches checksum-verified release archives for the static wall pages and the
metrics feed gateway, renders configuration from the shared dashboard catalog,
and serves both under nginx.

## Requirements

- `ansible-core >= 2.21.0`.
- `jacobpevans.apps.dashboard_catalog` (included by this role).
- `wall_release_base` set to the base URL hosting both release repositories.

## Usage

```yaml
- hosts: all
  roles:
    - role: jacobpevans.apps.wall
```

## Variables

See [meta/argument_specs.yml](meta/argument_specs.yml) and
[defaults/main.yml](defaults/main.yml) for all role variables and defaults.
