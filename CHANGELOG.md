# Changelog

## [0.26.3](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.26.2...v0.26.3) (2027-01-02)


### Bug Fixes

* **youtrack:** call the users role only for accounts marked for creation ([#171](https://github.com/jpe-ansible/ansible-collection-apps/issues/171)) ([8d8a22b](https://github.com/jpe-ansible/ansible-collection-apps/commit/8d8a22b970860492974adc6c70daa33a5e75829e))

## [0.26.2](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.26.1...v0.26.2) (2027-01-02)


### Bug Fixes

* read the package index once per hour in install steps ([#167](https://github.com/jpe-ansible/ansible-collection-apps/issues/167)) ([1dfa8b5](https://github.com/jpe-ansible/ansible-collection-apps/commit/1dfa8b5707f6e6dfda974f8216a9a5c6df47d262))


### Performance

* **youtrack:** create the agent accounts in one role call ([#168](https://github.com/jpe-ansible/ansible-collection-apps/issues/168)) ([6b0fa0a](https://github.com/jpe-ansible/ansible-collection-apps/commit/6b0fa0a4ded78204059ca23ab244dd15bb7943bf))

## [0.26.1](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.26.0...v0.26.1) (2027-01-02)


### Bug Fixes

* end async steps as soon as their work is done ([#164](https://github.com/jpe-ansible/ansible-collection-apps/issues/164)) ([83fc73f](https://github.com/jpe-ansible/ansible-collection-apps/commit/83fc73f7029b1099a0620eb345fefe597f2f994a))

## [0.26.0](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.25.2...v0.26.0) (2026-12-31)


### Features

* **iconify_api:** serve the pinned Iconify icon sets ([#160](https://github.com/jpe-ansible/ansible-collection-apps/issues/160)) ([4b8528e](https://github.com/jpe-ansible/ansible-collection-apps/commit/4b8528ed4ff6cffd6344ee2504e5b0ef598caa4b))

## [0.25.2](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.25.1...v0.25.2) (2026-12-31)


### Bug Fixes

* **homarr:** reach Jellyseerr and Proxmox at their direct addresses ([#158](https://github.com/jpe-ansible/ansible-collection-apps/issues/158)) ([c2afdb7](https://github.com/jpe-ansible/ansible-collection-apps/commit/c2afdb747129dceb960e448b7824d0f370f2bf4b))

## [0.25.1](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.25.0...v0.25.1) (2026-12-31)


### Bug Fixes

* **homarr:** apply the stored admin password on every converge ([#155](https://github.com/jpe-ansible/ansible-collection-apps/issues/155)) ([33debf9](https://github.com/jpe-ansible/ansible-collection-apps/commit/33debf9c3b866bff6349ef7fd109425e144a18fd))

## [0.25.0](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.24.2...v0.25.0) (2026-12-30)


### Features

* **nautobot:** let the MCP token view statuses and roles ([#143](https://github.com/jpe-ansible/ansible-collection-apps/issues/143)) ([c351b32](https://github.com/jpe-ansible/ansible-collection-apps/commit/c351b32cab5d57adbc060d187f5c5e55d2683cd6))

## [0.24.2](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.24.1...v0.24.2) (2026-12-30)


### Bug Fixes

* **dashboard_catalog:** probe only http and https routes ([#150](https://github.com/jpe-ansible/ansible-collection-apps/issues/150)) ([103babb](https://github.com/jpe-ansible/ansible-collection-apps/commit/103babb21957d75298905822f4b4f020bdf379ec))
* **homarr:** verify the build archive by its digest ([#149](https://github.com/jpe-ansible/ansible-collection-apps/issues/149)) ([e12b3e6](https://github.com/jpe-ansible/ansible-collection-apps/commit/e12b3e6b4c5832098211dd6807affd8058ee7755))

## [0.24.1](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.24.0...v0.24.1) (2026-12-29)


### Bug Fixes

* **vikunja:** let the Hermes task clerk use the tracker's built-in tools ([#144](https://github.com/jpe-ansible/ansible-collection-apps/issues/144)) ([eaad0e5](https://github.com/jpe-ansible/ansible-collection-apps/commit/eaad0e5c3091bbca070aef1d79fc15c101579003))

## [0.24.0](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.23.0...v0.24.0) (2026-12-29)


### Features

* **n8n-docker:** run 3.7.6 and stop the stack on request ([#140](https://github.com/jpe-ansible/ansible-collection-apps/issues/140)) ([d401e15](https://github.com/jpe-ansible/ansible-collection-apps/commit/d401e15f98be82af02552c5eb884755282a33822))

## [0.23.0](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.22.5...v0.23.0) (2026-12-29)


### Features

* **mailpit_docker:** wait for the SMTP port after a deployment ([#135](https://github.com/jpe-ansible/ansible-collection-apps/issues/135)) ([c14df42](https://github.com/jpe-ansible/ansible-collection-apps/commit/c14df4218ccaf10bfef8900525ac495b6a9947bd))


### Bug Fixes

* **mailpit_docker:** leave the Docker restart to docker_engine ([#136](https://github.com/jpe-ansible/ansible-collection-apps/issues/136)) ([4d41a3e](https://github.com/jpe-ansible/ansible-collection-apps/commit/4d41a3e3835b4da8f85258ceaee18e09ce901994))

## [0.22.5](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.22.4...v0.22.5) (2026-12-29)


### Bug Fixes

* **mailpit_docker:** let only root read the Compose file ([#131](https://github.com/jpe-ansible/ansible-collection-apps/issues/131)) ([3ce9849](https://github.com/jpe-ansible/ansible-collection-apps/commit/3ce9849acad7b0518d072467286b004b98556d0d))
* **mssql_docker:** report the import of the SQL samples as a change ([#132](https://github.com/jpe-ansible/ansible-collection-apps/issues/132)) ([b699271](https://github.com/jpe-ansible/ansible-collection-apps/commit/b69927124818b8fece1b88d01401c08a95565d53))
* **nautobot:** give an existing discovery job the declared schedule ([#130](https://github.com/jpe-ansible/ansible-collection-apps/issues/130)) ([ad40be2](https://github.com/jpe-ansible/ansible-collection-apps/commit/ad40be282f6892b5122d82733f461720a7e881ca))
* **zammad:** hide only the tasks that hold a secret ([#129](https://github.com/jpe-ansible/ansible-collection-apps/issues/129)) ([8f0f265](https://github.com/jpe-ansible/ansible-collection-apps/commit/8f0f265ee03aa81c442a68d4b08eba1c1e8863f7))

## [0.22.4](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.22.3...v0.22.4) (2026-12-29)


### Bug Fixes

* **galaxy:** ship only the files of the collection ([#126](https://github.com/jpe-ansible/ansible-collection-apps/issues/126)) ([9ab5df3](https://github.com/jpe-ansible/ansible-collection-apps/commit/9ab5df319b0648a6e3bdd4a11f2791a5ff448da5))

## [0.22.3](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.22.2...v0.22.3) (2026-12-28)


### Bug Fixes

* **vikunja:** replace a stored token only when Vikunja refuses it ([#123](https://github.com/jpe-ansible/ansible-collection-apps/issues/123)) ([f928a21](https://github.com/jpe-ansible/ansible-collection-apps/commit/f928a21e68ad90a8d8ac47a23d5b7f577f4cdc27))

## [0.22.2](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.22.1...v0.22.2) (2026-12-28)


### Bug Fixes

* **zammad:** give the single sign-on account every incident group ([#119](https://github.com/jpe-ansible/ansible-collection-apps/issues/119)) ([6ee9b31](https://github.com/jpe-ansible/ansible-collection-apps/commit/6ee9b319e00cefdd45dc4f07705910c25294f7ba))

## [0.22.1](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.22.0...v0.22.1) (2026-12-28)


### Bug Fixes

* **phpipam:** create the database folder only before its first start ([d6413a6](https://github.com/jpe-ansible/ansible-collection-apps/commit/d6413a6144db4aa7f7b794f72df31496879c0976))
* **phpipam:** leave an initialized database folder alone ([#116](https://github.com/jpe-ansible/ansible-collection-apps/issues/116)) ([d6413a6](https://github.com/jpe-ansible/ansible-collection-apps/commit/d6413a6144db4aa7f7b794f72df31496879c0976))

## [0.22.0](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.21.0...v0.22.0) (2026-12-28)


### Features

* **nautobot:** remove the inventory export job and its schedule ([#113](https://github.com/jpe-ansible/ansible-collection-apps/issues/113)) ([d55a340](https://github.com/jpe-ansible/ansible-collection-apps/commit/d55a340c4f4ce2f87c4f396299f27188a3e7d5f8))

## [0.21.0](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.20.0...v0.21.0) (2026-12-28)


### Features

* **vikunja:** rename the worded size labels to effort ([#110](https://github.com/jpe-ansible/ansible-collection-apps/issues/110)) ([2d2e0c7](https://github.com/jpe-ansible/ansible-collection-apps/commit/2d2e0c77badf20d176ecc588e22ad50b22f9887a))

## [0.20.0](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.19.2...v0.20.0) (2026-12-28)


### Features

* **vikunja:** declare the job size labels of the work management standard ([#107](https://github.com/jpe-ansible/ansible-collection-apps/issues/107)) ([2e15e6c](https://github.com/jpe-ansible/ansible-collection-apps/commit/2e15e6c28c58192880f24f29db63f2df29305bff))

## [0.19.2](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.19.1...v0.19.2) (2026-12-27)


### Bug Fixes

* **renovate:** track every version pin ([#103](https://github.com/jpe-ansible/ansible-collection-apps/issues/103)) ([4693bb5](https://github.com/jpe-ansible/ansible-collection-apps/commit/4693bb5b89a11eea11fccd507d2ae42739155ba4))

## [0.19.1](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.19.0...v0.19.1) (2026-12-27)


### Bug Fixes

* **vikunja:** apply the stored password to an existing admin ([#100](https://github.com/jpe-ansible/ansible-collection-apps/issues/100)) ([25238bc](https://github.com/jpe-ansible/ansible-collection-apps/commit/25238bc10c1946abee97b57d107867222e449dcf))

## [0.19.0](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.18.0...v0.19.0) (2026-12-27)


### Features

* **repo_mirror:** keep local copies of starred repositories ([#96](https://github.com/jpe-ansible/ansible-collection-apps/issues/96)) ([25aa5e7](https://github.com/jpe-ansible/ansible-collection-apps/commit/25aa5e717fb0de30e8f1df98d8f0c387cea8fda6))

## [0.18.0](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.17.0...v0.18.0) (2026-12-27)


### Features

* **n8n-docker:** send outbound calls through an optional proxy ([#93](https://github.com/jpe-ansible/ansible-collection-apps/issues/93)) ([d3554b9](https://github.com/jpe-ansible/ansible-collection-apps/commit/d3554b96b30ffbd36ade5e3bdf865c6f7a0ca040))
* **nomad:** add the offline library role ([#92](https://github.com/jpe-ansible/ansible-collection-apps/issues/92)) ([1323bf7](https://github.com/jpe-ansible/ansible-collection-apps/commit/1323bf71670fa238e6bf17f8921bc3314559064c))


### Bug Fixes

* **n8n-docker:** align image pin ([#87](https://github.com/jpe-ansible/ansible-collection-apps/issues/87)) ([05b2666](https://github.com/jpe-ansible/ansible-collection-apps/commit/05b266614b3731fcacdc862d344f692dc3fab8f4))

## [0.17.0](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.16.2...v0.17.0) (2026-12-27)


### Features

* import declared n8n credentials and publish workflows ([#86](https://github.com/jpe-ansible/ansible-collection-apps/issues/86)) ([2769fae](https://github.com/jpe-ansible/ansible-collection-apps/commit/2769faed16cc6e8fe73d44a405e14ab0017abfe8))


### Bug Fixes

* **vikunja:** reject cyclic project ancestry ([#88](https://github.com/jpe-ansible/ansible-collection-apps/issues/88)) ([a3a6ca1](https://github.com/jpe-ansible/ansible-collection-apps/commit/a3a6ca1f5e23f8ea7acb2fbb66a29bbda738235d))

## [0.16.2](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.16.1...v0.16.2) (2026-12-26)


### Performance

* **vikunja:** sign in once per account and reuse the session ([#83](https://github.com/jpe-ansible/ansible-collection-apps/issues/83)) ([0afaf4e](https://github.com/jpe-ansible/ansible-collection-apps/commit/0afaf4e23caf96acef7d7ed135fa16d778ba8773))

## [0.16.1](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.16.0...v0.16.1) (2026-12-26)


### Performance

* **vikunja:** read each project's shares once and write only the differences ([#80](https://github.com/jpe-ansible/ansible-collection-apps/issues/80)) ([fdac5bd](https://github.com/jpe-ansible/ansible-collection-apps/commit/fdac5bd22f57a55f322037360cecd2329b8ff37e))

## [0.16.0](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.15.0...v0.16.0) (2026-12-26)


### Features

* **vikunja:** declare a board of its own for the role pepper ([#77](https://github.com/jpe-ansible/ansible-collection-apps/issues/77)) ([7db66e5](https://github.com/jpe-ansible/ansible-collection-apps/commit/7db66e5914574c8b1d7704d2f6f26406e6746f8b))

## [0.15.0](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.14.0...v0.15.0) (2026-12-26)


### Features

* **vikunja:** give the coding work loop its own permission map ([#74](https://github.com/jpe-ansible/ansible-collection-apps/issues/74)) ([39bf09b](https://github.com/jpe-ansible/ansible-collection-apps/commit/39bf09beb704b2a7743ee7b93abe2f40eafce430))

## [0.14.0](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.13.0...v0.14.0) (2026-12-26)


### Features

* **vikunja:** declare the size labels ([#71](https://github.com/jpe-ansible/ansible-collection-apps/issues/71)) ([2219c48](https://github.com/jpe-ansible/ansible-collection-apps/commit/2219c48848541049951a1923eff63936bcff25af))

## [0.13.0](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.12.0...v0.13.0) (2026-12-26)


### Features

* **vikunja:** add the role and labels of the coding work loop ([#68](https://github.com/jpe-ansible/ansible-collection-apps/issues/68)) ([bcd81fa](https://github.com/jpe-ansible/ansible-collection-apps/commit/bcd81fa4d9d4a9443784a1f14fe79005041d6a10))

## [0.12.0](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.11.0...v0.12.0) (2026-12-25)


### Features

* meet the Ansible collection requirements ([#65](https://github.com/jpe-ansible/ansible-collection-apps/issues/65)) ([7e24aff](https://github.com/jpe-ansible/ansible-collection-apps/commit/7e24aff35d16a37cf05bc025314254377be4b136))

## [0.11.0](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.10.0...v0.11.0) (2026-12-25)


### Features

* **vikunja:** share the board of the checks with the agents that they test ([#61](https://github.com/jpe-ansible/ansible-collection-apps/issues/61)) ([1d52aae](https://github.com/jpe-ansible/ansible-collection-apps/commit/1d52aaee70468bdef76801653e4cff769c302fe3))


### Bug Fixes

* **homarr:** keep the first instance on 1.x ([#62](https://github.com/jpe-ansible/ansible-collection-apps/issues/62)) ([c509533](https://github.com/jpe-ansible/ansible-collection-apps/commit/c5095339eae886fa825119869adf87b7baacb1ea))

## [0.10.0](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.9.1...v0.10.0) (2026-12-25)


### Features

* **vikunja:** give each Hermes agent its own board ([#55](https://github.com/jpe-ansible/ansible-collection-apps/issues/55)) ([160c62f](https://github.com/jpe-ansible/ansible-collection-apps/commit/160c62f92d8247b1bf7a5ca915129544688fc1c0))

## [0.9.1](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.9.0...v0.9.1) (2026-12-25)


### Bug Fixes

* **mailpit_docker:** restart Mailpit in a deployment without a plane host ([#56](https://github.com/jpe-ansible/ansible-collection-apps/issues/56)) ([5956a84](https://github.com/jpe-ansible/ansible-collection-apps/commit/5956a84d3a568565149239301149ef56bef76e10))

## [0.9.0](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.8.0...v0.9.0) (2026-12-25)


### Features

* describe glance and wall and bring the wall up to date ([#49](https://github.com/jpe-ansible/ansible-collection-apps/issues/49)) ([8f733a3](https://github.com/jpe-ansible/ansible-collection-apps/commit/8f733a3958ac5af5fc1aa0ca3cc20eeed5845e25))
* describe the arguments of the remaining roles ([#51](https://github.com/jpe-ansible/ansible-collection-apps/issues/51)) ([1651a81](https://github.com/jpe-ansible/ansible-collection-apps/commit/1651a819d25878687a5df52b6b306d1d9b259fc5))


### Bug Fixes

* **vikunja:** check the agent identities beside their roles ([#39](https://github.com/jpe-ansible/ansible-collection-apps/issues/39)) ([1211af2](https://github.com/jpe-ansible/ansible-collection-apps/commit/1211af22ab1849a449ceb583ae76c5f6656cc656))

## [0.8.0](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.7.0...v0.8.0) (2026-12-24)


### Features

* **agent:** qwen-code-local run j-2e05f93cfb7f1aa2 ([1692cdb](https://github.com/jpe-ansible/ansible-collection-apps/commit/1692cdb0baa3e5dce0324d14f318d24497c19555))
* **agent:** qwen-code-local run j-dbeca72eb8a317fc ([29bee99](https://github.com/jpe-ansible/ansible-collection-apps/commit/29bee99c1187cb3b2197bbf144be4c42474a69c9))
* describe the arguments of mailpit_docker and static_site and idrac_kvm_docker ([#44](https://github.com/jpe-ansible/ansible-collection-apps/issues/44)) ([1692cdb](https://github.com/jpe-ansible/ansible-collection-apps/commit/1692cdb0baa3e5dce0324d14f318d24497c19555))
* describe the arguments of n8n_docker ([#46](https://github.com/jpe-ansible/ansible-collection-apps/issues/46)) ([29bee99](https://github.com/jpe-ansible/ansible-collection-apps/commit/29bee99c1187cb3b2197bbf144be4c42474a69c9))

## [0.7.0](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.6.0...v0.7.0) (2026-12-24)


### Features

* **agent:** qwen-code-local run j-aa8ac0a6327773fd ([1438627](https://github.com/jpe-ansible/ansible-collection-apps/commit/1438627190cc9a6b2f14ef56e256220c3e30a684))
* describe the arguments of homepage and dashboard_catalog ([#40](https://github.com/jpe-ansible/ansible-collection-apps/issues/40)) ([1438627](https://github.com/jpe-ansible/ansible-collection-apps/commit/1438627190cc9a6b2f14ef56e256220c3e30a684))

## [0.6.0](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.5.0...v0.6.0) (2026-12-24)


### Features

* **vikunja:** keep a declared list of projects ([#34](https://github.com/jpe-ansible/ansible-collection-apps/issues/34)) ([458efa3](https://github.com/jpe-ansible/ansible-collection-apps/commit/458efa313e127ab0268665d8363edb8815bec6a4))

## [0.5.0](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.4.0...v0.5.0) (2026-12-24)


### Features

* **zammad:** let the ticket clerk read named groups without writing ([#32](https://github.com/jpe-ansible/ansible-collection-apps/issues/32)) ([9578739](https://github.com/jpe-ansible/ansible-collection-apps/commit/95787399c8a7eacf521f7c4dd9c19a045ce9a4d7))

## [0.4.0](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.3.0...v0.4.0) (2026-12-24)


### Features

* **youtrack:** share tags and saved searches with other accounts ([#29](https://github.com/jpe-ansible/ansible-collection-apps/issues/29)) ([ba31af6](https://github.com/jpe-ansible/ansible-collection-apps/commit/ba31af69b9fcc18546a032f03bc64dfe21e699e7))

## [0.3.0](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.2.0...v0.3.0) (2026-12-24)


### Features

* **nautobot:** add the role from ansible-proxmox-apps ([#27](https://github.com/jpe-ansible/ansible-collection-apps/issues/27)) ([6ec46c7](https://github.com/jpe-ansible/ansible-collection-apps/commit/6ec46c7ed5b4b035ed80d8f5a27be994cc247a26))
* **youtrack:** add the role from ansible-proxmox-apps ([#24](https://github.com/jpe-ansible/ansible-collection-apps/issues/24)) ([0232d54](https://github.com/jpe-ansible/ansible-collection-apps/commit/0232d5407cabaa96be0f5e9e31072c0a3d1ac6ef))

## [0.2.0](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.1.4...v0.2.0) (2026-12-23)


### Features

* **vikunja:** bring vikunja and zammad level with ansible-proxmox-apps ([#20](https://github.com/jpe-ansible/ansible-collection-apps/issues/20)) ([608511d](https://github.com/jpe-ansible/ansible-collection-apps/commit/608511dfa206d855e5bde7ecb44ef00cb1cfb533))

## [0.1.4](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.1.3...v0.1.4) (2026-12-23)


### Bug Fixes

* **immich:** size the server by its guest and check files weekly ([#17](https://github.com/jpe-ansible/ansible-collection-apps/issues/17)) ([0ed40bf](https://github.com/jpe-ansible/ansible-collection-apps/commit/0ed40bf32ca4c79335791c50c6b44374a46c281c))

## [0.1.3](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.1.2...v0.1.3) (2026-12-21)


### Bug Fixes

* **leantime:** clear generated package manifests on a version change ([#14](https://github.com/jpe-ansible/ansible-collection-apps/issues/14)) ([d090a84](https://github.com/jpe-ansible/ansible-collection-apps/commit/d090a846326d2a5f130c32405d400c6e012d8a1a))

## [0.1.2](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.1.1...v0.1.2) (2026-12-21)


### Bug Fixes

* **roles:** sync shared roles with the source ([#12](https://github.com/jpe-ansible/ansible-collection-apps/issues/12)) ([fbb32b6](https://github.com/jpe-ansible/ansible-collection-apps/commit/fbb32b6ae76940b0d79d1b1a665bdb058148df72))
* **vikunja:** use colon names for tracker labels ([#10](https://github.com/jpe-ansible/ansible-collection-apps/issues/10)) ([3c18a3e](https://github.com/jpe-ansible/ansible-collection-apps/commit/3c18a3eb82c23305d18ff11417860192ef399500))

## [0.1.1](https://github.com/jpe-ansible/ansible-collection-apps/compare/v0.1.0...v0.1.1) (2026-12-19)


### Bug Fixes

* **leantime:** double backslashes in the database password literal ([#7](https://github.com/jpe-ansible/ansible-collection-apps/issues/7)) ([d21d820](https://github.com/jpe-ansible/ansible-collection-apps/commit/d21d820aa91f5ed389414f05a7caaa2e356a3acf))

## 0.1.0 (2026-12-19)


### Features

* import the apps roles ([#1](https://github.com/jpe-ansible/ansible-collection-apps/issues/1)) ([f646e97](https://github.com/jpe-ansible/ansible-collection-apps/commit/f646e978d18db84a1cf469ee7c97e134ce880ae1))

## Changelog
