# iconify_api

Run the maintained Iconify API package as an unprivileged systemd service on
Debian 12 or Debian 13. The role installs Node.js 24 from the signed NodeSource
apt repository because Debian's Node.js packages do not meet the API's
`>=22.20.0` engine requirement.

The package files pin `@iconify/api` 3.2.0 and `@iconify/json` 2.2.573. The
JSON package is about 850 MB unpacked. npm installs it with `npm ci
--ignore-scripts`; the packages do not need install lifecycle scripts.
`overrides` lifts `css-select` to 7.0.0, the first version that requires a
`domutils` release without known vulnerabilities.

The API's default `full` source downloads updated icon data at startup. This
role selects `ICONIFY_SOURCE=none` and links the API's built-in `icons`
directory to the pinned package's JSON directory. Local JSON files are copied
into that directory, so all pinned public sets and local sets load from disk.
The update endpoint is disabled with `ALLOW_UPDATE=false`.

## Variables

| Variable | Default | Description |
| --- | --- | --- |
| `iconify_api_install_dir` | `/opt/iconify-api` | npm install and service working directory |
| `iconify_api_port` | `3000` | HTTP listen port |
| `iconify_api_local_sets` | `[]` | Control-node JSON files copied into the Iconify sets directory |

## Usage

```yaml
- hosts: all
  become: true
  roles:
    - role: jacobpevans.apps.iconify_api
      iconify_api_port: 3000
      iconify_api_local_sets:
        - files/example-icons.json
```

Local files must use Iconify's JSON format. Include an `info` object with
`name`, `author`, and `license` to make a local set visible to `/search`.

The service listens on `0.0.0.0` and restarts when its unit, locked packages,
or copied local JSON files change.
