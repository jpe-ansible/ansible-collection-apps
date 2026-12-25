# leantime

Installs Leantime natively with nginx, PHP-FPM, and a local MariaDB database,
with OpenID Connect sign-in configuration and a daily database backup timer.

## Requirements

- `ansible-core >= 2.21.0`.
- Debian (bookworm or trixie).
- `dryvist.homelab.openbao_secrets` (included by this role to validate
  required secrets).

## Usage

```yaml
- hosts: all
  roles:
    - role: jacobpevans.apps.leantime
```

## Variables

See [meta/argument_specs.yml](meta/argument_specs.yml) and
[defaults/main/](defaults/main/) for all role variables and defaults.
