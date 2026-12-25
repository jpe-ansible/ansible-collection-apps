# mailpit_docker

Deploys the Mailpit SMTP relay and web interface as a Docker container via
Compose, forwarding messages to an upstream SMTP relay configured from
environment variables.

## Requirements

- `ansible-core >= 2.21.0`.
- Debian (bookworm or trixie) or Ubuntu (jammy or noble).
- `jacobpevans.platform.docker_engine` (role dependency).
- `community.docker` collection.

## Usage

```yaml
- hosts: all
  roles:
    - role: jacobpevans.apps.mailpit_docker
```

## Variables

See [meta/argument_specs.yml](meta/argument_specs.yml) and
[defaults/main.yml](defaults/main.yml) for all role variables and defaults.
