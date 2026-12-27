# ansible-collection-apps

Ansible collection for self-hosted collaboration and dashboard apps. Galaxy name: `jacobpevans.apps`.

## Roles

| Role | Purpose |
| --- | --- |
| `jacobpevans.apps.vikunja` | Vikunja task management (issue #141) — native single Go binary, web/API on one port... |
| `jacobpevans.apps.zammad` | Zammad ITSM/ticketing + knowledge base as the homelab's incident-management system of... |
| `jacobpevans.apps.leantime` | Leantime project management, installed natively (nginx, PHP-FPM, local MariaDB; no... |
| `jacobpevans.apps.youtrack` | Configures YouTrack Hub: sign-in module, agent accounts, declared projects, state bundles and custom fields |
| `jacobpevans.apps.homarr` | homarr |
| `jacobpevans.apps.homepage` | Deploy the gethomepage dashboard as a Docker container |
| `jacobpevans.apps.glance` | glance |
| `jacobpevans.apps.dashboard_catalog` | dashboard catalog |
| `jacobpevans.apps.wall` | wall |
| `jacobpevans.apps.static_site` | Serve a static document root over plain HTTP with nginx behind a TLS-terminating reverse proxy |
| `jacobpevans.apps.immich` | Deploy Immich (self-hosted photo/video backup) as Docker-in-LXC |
| `jacobpevans.apps.nautobot` | Nautobot inventory and IP address management, installed natively, with its seed jobs, export and backups |
| `jacobpevans.apps.phpipam` | Deploy phpIPAM (IP address management) via Docker Compose in LXC |
| `jacobpevans.apps.n8n_docker` | Self-hosted n8n workflow automation (Community Edition) in Docker Compose on an LXC... |
| `jacobpevans.apps.nomad` | Project NOMAD, the offline library, in Docker Compose, with the archives it keeps set by its HTTP API |
| [`jacobpevans.apps.repo_mirror`](roles/repo_mirror/README.md) | Keep local Forgejo copies of public GitHub stars with gitea-mirror |
| `jacobpevans.apps.mailpit_docker` | Deploy Mailpit SMTP relay as a Docker container |
| `jacobpevans.apps.idrac_kvm_docker` | Deploy domistyle/idrac6 HTML5 iDRAC KVM viewer as Docker containers (one per iDRAC) |
| `jacobpevans.apps.mssql_docker` | Deploy Microsoft SQL Server 2022 in Docker on an LXC container |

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

## Licence

Apache-2.0. See [LICENSE](LICENSE).
