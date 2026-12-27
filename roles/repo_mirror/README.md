# repo_mirror

Keep local copies of public GitHub stars in rootless Forgejo. Both services use
SQLite. Mount a separate filesystem at `repo_mirror_data_dir` (default
`/opt/repo-mirror`) before running the role, including in check mode.

## Usage

Supply the variables below from inventory and a secret store. Use the GitHub
login that owns the token. Grant the fine-grained token only **Starring: read**
and access to public repositories.

```yaml
- hosts: all
  become: true
  roles:
    - role: jacobpevans.apps.repo_mirror
      repo_mirror_forgejo_url: "{{ forgejo_url }}"
      repo_mirror_github_username: "{{ github_login }}"
      repo_mirror_github_token: "{{ github_stars_token }}"
      repo_mirror_admin_username: "{{ forgejo_admin }}"
      repo_mirror_admin_email: "{{ admin_email }}"
      repo_mirror_admin_password: "{{ forgejo_password }}"
      repo_mirror_dashboard_password: "{{ dashboard_password }}"
      repo_mirror_secret_key: "{{ forgejo_secret_key }}"
      repo_mirror_internal_token: "{{ forgejo_internal_token }}"
      repo_mirror_jwt_secret: "{{ forgejo_jwt_secret }}"
      repo_mirror_auth_secret: "{{ dashboard_auth_secret }}"
      repo_mirror_encryption_secret: "{{ dashboard_encryption_secret }}"
```

Use independent, stable secrets. Forgejo's `forgejo generate secret` supports
`SECRET_KEY`, `INTERNAL_TOKEN`, and `JWT_SECRET`. The last is 32 random bytes
encoded as unpadded URL-safe base64. Use at least 32 random bytes each for the
dashboard keys. Back up the whole mount and the keys together.

Forgejo serves HTTP on port 3000. Set its external URL to the address readers
use through a TLS proxy. SSH and self-registration are disabled. The dashboard
listens on loopback port 4321 only. The role creates the first accounts,
issues a scoped Forgejo token, and starts the scheduler. Passwords are for
initial setup. Changing them in inventory does not reset existing accounts.

## What gets copied

[Gitea Mirror](https://github.com/RayLabsHQ/gitea-mirror/blob/v3.99.4/www/src/pages/docs/environment-variables.mdx)
discovers stars at startup and daily. Only public stars owned by others get
automatic copies. An individual star can belong to an organization. The role
does not subscribe to whole organizations or create destination organizations.
It adds the owner to mirror names to distinguish repositories with the same name.

The import filter compares GitHub's reported packed Git size against 1024
decimal MB. Unknown sizes pass. Existing copies stay when a star goes away,
the source disappears, or the repository grows larger. The filter does not
cap later pulls. The daily scheduler checks for changes and asks Forgejo to
sync. Forgejo's independent polling job is off.

The dashboard stores these settings on first use. Later dashboard edits
persist until the corresponding environment value changes.
