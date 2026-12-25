# dashboard_catalog

Builds the shared service catalog facts from the published ingress route table so
dashboard roles render from a single list of fronted services.

## Requirements

- `ansible-core >= 2.21.0`.
- Published ingress route entries in `dashboard_catalog_ingress` (defaults to
  `tofu_data.ingress` or an empty list).
- A base domain supplied via `dashboard_catalog_base_domain` (defaults to the
  `PROXMOX_SUBDOMAIN` environment variable).

## Usage

```yaml
- hosts: all
  roles:
    - role: jacobpevans.apps.dashboard_catalog
```

## Variables

See [meta/argument_specs.yml](meta/argument_specs.yml) and
[defaults/main.yml](defaults/main.yml) for all role variables and defaults.
