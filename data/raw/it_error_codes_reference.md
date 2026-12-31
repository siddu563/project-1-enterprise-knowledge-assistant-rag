# Internal IT Error Code Reference (SOP-IT-003)

## Page 1
- `ERR-VPN-09`: Expired client TLS certificate. Resolution: Run `apex-vpn --renew-cert` and re-authenticate via Okta.
- `ERR-SSO-401`: Clock skew exceeds 5 minutes. Resolution: Enable automatic NTP time sync.
- `ERR-GIT-503`: Git mirror maintenance or exhausted SSH key. Resolution: Verify key expiry at `git.apexnova.internal/keys`.
- `ERR-K8S-137`: Pod terminated (OOMKilled). Resolution: Increase container memory limit in Helm values.
- `ERR-DB-204`: Read-replica lag exceeds 30 seconds. Resolution: Route critical reads to primary writer.
