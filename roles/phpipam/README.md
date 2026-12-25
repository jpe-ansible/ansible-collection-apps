# phpipam

Deploys phpIPAM web, scheduled maintenance cron, and MariaDB containers via
Docker Compose.

## Requirements

- `ansible-core >= 2.21.0`.
- Debian (bookworm or trixie).
- `jacobpevans.platform.docker_engine` (role dependency).
- `community.docker` collection.

## Usage

```yaml
- hosts: all
  roles:
    - role: jacobpevans.apps.phpipam
```

## Variables

See [meta/argument_specs.yml](meta/argument_specs.yml) and
[defaults/main.yml](defaults/main.yml) for all role variables and defaults.
