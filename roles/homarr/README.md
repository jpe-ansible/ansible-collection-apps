# homarr

Installs and configures Homarr from a pinned installer recipe, writes its
environment file, and reconciles boards and integrations through the Homarr API.

## Requirements

- `ansible-core >= 2.21.0`.
- `jacobpevans.apps.dashboard_catalog` (included by this role).
- `jacobpevans.platform.apt_recovery` (imported by this role).
- `dryvist.homelab.openbao_secrets` (included when seeding or publishing
  credentials).

## Usage

```yaml
- hosts: all
  roles:
    - role: jacobpevans.apps.homarr
```

## Variables

See [meta/argument_specs.yml](meta/argument_specs.yml) and
[defaults/main/](defaults/main/) for all role variables and defaults.
