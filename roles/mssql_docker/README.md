# mssql_docker

Deploys Microsoft SQL Server 2022 as a Docker container with configurable memory
limits, published database port, and optional sample database restoration.

## Requirements

- `ansible-core >= 2.21.0`.
- Debian (bookworm or trixie) or Ubuntu (jammy or noble).
- `jacobpevans.platform.docker_engine` (role dependency).
- `community.docker` collection.
- Administrator password supplied via `mssql_docker_sa_password`.

## Usage

```yaml
- hosts: all
  roles:
    - role: jacobpevans.apps.mssql_docker
```

## Variables

See [meta/argument_specs.yml](meta/argument_specs.yml) and
[defaults/main.yml](defaults/main.yml) for all role variables and defaults.
