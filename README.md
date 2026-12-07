# ansible-collection-apps

Ansible collection for self-hosted collaboration and dashboard apps. Galaxy name: `jpe_ansible.apps`.

## Roles

| Role | Purpose |
| --- | --- |
| `jpe_ansible.apps.vikunja` | >- |
| `jpe_ansible.apps.zammad` | >- |
| `jpe_ansible.apps.leantime` | >- |
| `jpe_ansible.apps.homarr` | homarr |
| `jpe_ansible.apps.homepage` | Deploy the gethomepage dashboard as a Docker container |
| `jpe_ansible.apps.glance` | glance |
| `jpe_ansible.apps.dashboard_catalog` | dashboard catalog |
| `jpe_ansible.apps.wall` | wall |
| `jpe_ansible.apps.static_site` | Serve a static document root over plain HTTP with nginx behind a TLS-terminating reverse proxy |
| `jpe_ansible.apps.immich` | Deploy Immich (self-hosted photo/video backup) as Docker-in-LXC |
| `jpe_ansible.apps.homeassistant` | Deploy Home Assistant as a Docker container in LXC (host networking) |
| `jpe_ansible.apps.phpipam` | Deploy phpIPAM (IP address management) via Docker Compose in LXC |
| `jpe_ansible.apps.homebox` | >- |
| `jpe_ansible.apps.n8n_docker` | >- |
| `jpe_ansible.apps.mailpit_docker` | Deploy Mailpit SMTP relay as a Docker container |
| `jpe_ansible.apps.ntfy_docker` | Deploy ntfy push notification server as a Docker container |
| `jpe_ansible.apps.idrac_kvm_docker` | Deploy domistyle/idrac6 HTML5 iDRAC KVM viewer as Docker containers (one per iDRAC) |
| `jpe_ansible.apps.mssql_docker` | Deploy Microsoft SQL Server 2022 in Docker on an LXC container |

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
    - role: jpe_ansible.apps.vikunja
```

## Licence

Apache-2.0. See [LICENSE](LICENSE).
