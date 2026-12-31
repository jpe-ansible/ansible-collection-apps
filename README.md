# ansible-collection-apps

Ansible collection for self-hosted collaboration and dashboard apps. Galaxy name: `jacobpevans.apps`.

## Supported systems

| Role | Purpose | Systems |
| --- | --- | --- |
| [vikunja](roles/vikunja/README.md) | Task management service | Debian 12, Debian 13 |
| [zammad](roles/zammad/README.md) | IT support and ticketing service | Debian 12, Debian 13 |
| [leantime](roles/leantime/README.md) | Project management service | Debian 12, Debian 13 |
| [youtrack](roles/youtrack/README.md) | Configure YouTrack projects and fields | not declared |
| [homarr](roles/homarr/README.md) | Dashboard | not declared |
| [homepage](roles/homepage/README.md) | Dashboard container | Debian 12, Debian 13 |
| [glance](roles/glance/README.md) | Dashboard | not declared |
| [dashboard_catalog](roles/dashboard_catalog/README.md) | Dashboard catalog | not declared |
| [wall](roles/wall/README.md) | Dashboard | not declared |
| [iconify_api](roles/iconify_api/README.md) | Iconify API and icon sets | Debian 12, Debian 13 |
| [static_site](roles/static_site/README.md) | Static HTTP site behind a TLS proxy | Debian 12, Debian 13; Ubuntu 22.04, Ubuntu 24.04 |
| [immich](roles/immich/README.md) | Photo and video backup service | Debian 12, Debian 13 |
| [nautobot](roles/nautobot/README.md) | Inventory and IP address management | Debian 12, Debian 13 |
| [phpipam](roles/phpipam/README.md) | IP address management service | Debian 12, Debian 13 |
| [n8n_docker](roles/n8n_docker/README.md) | Workflow automation service | Debian 12 |
| [nomad](roles/nomad/README.md) | Offline library service | Debian 12, Debian 13 |
| [repo_mirror](roles/repo_mirror/README.md) | Mirror public GitHub repositories | not declared |
| [mailpit_docker](roles/mailpit_docker/README.md) | SMTP test relay | Debian 12, Debian 13; Ubuntu 22.04, Ubuntu 24.04 |
| [idrac_kvm_docker](roles/idrac_kvm_docker/README.md) | iDRAC KVM viewer containers | Debian 12, Debian 13; Ubuntu 22.04, Ubuntu 24.04 |
| [mssql_docker](roles/mssql_docker/README.md) | SQL Server container | Debian 12, Debian 13; Ubuntu 22.04, Ubuntu 24.04 |

Systems are those that the role metadata declares or a Molecule scenario runs.

The glance and vikunja roles download amd64 binaries.

## Tested with

- `ansible-core` 2.21 and 2.22

## Install

```yaml
collections:
  - name: https://github.com/jpe-ansible/ansible-collection-apps.git
    type: git
    version: v0
  # Not on Galaxy, so galaxy.yml cannot list them. Install them beside this collection.
  - name: https://github.com/jpe-ansible/ansible-collection-platform.git
    type: git
    version: v0
  - name: https://github.com/jpe-ansible/homelab-contracts.git#/ansible/
    type: git
    version: v5
```

To build and install from a local checkout:

```sh
ansible-galaxy collection build
ansible-galaxy collection install ./jacobpevans-apps-*.tar.gz
```

## Use

```yaml
- hosts: all
  roles:
    - role: jacobpevans.apps.vikunja
```

## Support and contributing

Report issues on [GitHub Issues](https://github.com/jpe-ansible/ansible-collection-apps/issues).
This collection follows the [Ansible Code of Conduct](https://docs.ansible.com/ansible/latest/community/code_of_conduct.html).
Releases follow semantic versioning; see [CHANGELOG.md](CHANGELOG.md) for changes.
See the
[Ansible collection contributor guide](https://docs.ansible.com/projects/ansible/latest/community/collection_contributors/collection_requirements.html).

## License

License: Apache-2.0. See [LICENSE](LICENSE).
