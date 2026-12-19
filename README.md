# ansible-collection-apps

Ansible collection for self-hosted collaboration and dashboard apps. Galaxy name: `jacobpevans.apps`.

## Roles

| Role | Purpose |
| --- | --- |
| `jacobpevans.apps.vikunja` | >- |
| `jacobpevans.apps.zammad` | >- |
| `jacobpevans.apps.leantime` | >- |
| `jacobpevans.apps.homarr` | homarr |
| `jacobpevans.apps.homepage` | Deploy the gethomepage dashboard as a Docker container |
| `jacobpevans.apps.glance` | glance |
| `jacobpevans.apps.dashboard_catalog` | dashboard catalog |
| `jacobpevans.apps.wall` | wall |
| `jacobpevans.apps.static_site` | Serve a static document root over plain HTTP with nginx behind a TLS-terminating reverse proxy |
| `jacobpevans.apps.immich` | Deploy Immich (self-hosted photo/video backup) as Docker-in-LXC |
| `jacobpevans.apps.homeassistant` | Deploy Home Assistant as a Docker container in LXC (host networking) |
| `jacobpevans.apps.phpipam` | Deploy phpIPAM (IP address management) via Docker Compose in LXC |
| `jacobpevans.apps.homebox` | >- |
| `jacobpevans.apps.n8n_docker` | >- |
| `jacobpevans.apps.mailpit_docker` | Deploy Mailpit SMTP relay as a Docker container |
| `jacobpevans.apps.ntfy_docker` | Deploy ntfy push notification server as a Docker container |
| `jacobpevans.apps.idrac_kvm_docker` | Deploy domistyle/idrac6 HTML5 iDRAC KVM viewer as Docker containers (one per iDRAC) |
| `jacobpevans.apps.mssql_docker` | Deploy Microsoft SQL Server 2022 in Docker on an LXC container |

## Install

```yaml
collections:
  - name: https://github.com/jpe-ansible/ansible-collection-apps.git
    type: git
    version: v0
```

## Use

```yaml
- hosts: all
  roles:
    - role: jacobpevans.apps.vikunja
```

## Licence

Apache-2.0. See [LICENSE](LICENSE).
