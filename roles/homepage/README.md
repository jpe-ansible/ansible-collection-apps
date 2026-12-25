# homepage

Deploys the gethomepage dashboard as a Docker container via Compose, rendering
its configuration from the shared dashboard catalog.

## Requirements

- `ansible-core >= 2.21.0`.
- Debian (bookworm or trixie).
- `jacobpevans.platform.docker_engine` (role dependency).
- `jacobpevans.apps.dashboard_catalog` (included by this role).
- `community.docker` collection.

## Usage

```yaml
- hosts: all
  roles:
    - role: jacobpevans.apps.homepage
```

## Variables

See [meta/argument_specs.yml](meta/argument_specs.yml) and
[defaults/main.yml](defaults/main.yml) for all role variables and defaults.
