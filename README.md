# pve-cpu-wait-exporter

Connects to the Proxmox VE API and exposes CPU wait (ready time) per node as a Prometheus metric via `/metrics` endpoint.

CPU wait is the time a vCPU is ready to run but has to wait because the physical CPU is busy. High CPU wait indicates CPU overcommit on the cluster.

## Exposed Metric

| Metric | Type | Description |
|--------|------|-------------|
| `pve_cpu_wait_ratio` | gauge | CPU wait ratio per node (0-1) |

## Docker Hub

```bash
docker pull caglaryalcin/pve-cpu-wait-exporter:latest
```

## Environment Variables

| Variable | Description |
|----------|-------------|
| `PVE_HOST` | Proxmox VE node IP address (e.g. 10.0.0.210) |
| `PVE_USER` | Proxmox user (e.g. root@pam) |
| `PVE_PASSWORD` | Proxmox password |

## Docker Usage

```bash
docker run -d \
  -e PVE_HOST=10.0.0.210 \
  -e PVE_USER=root@pam \
  -e PVE_PASSWORD=yourpassword \
  -p 9222:9222 \
  caglaryalcin/pve-cpu-wait-exporter:latest
```

Metrics available at `http://localhost:9222/metrics` 

## Kubernetes Usage

Can be added as a sidecar container to an existing `prometheus-proxmox` deployment.

### Secret

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: prometheus-proxmox-config
stringData:
  PVE_HOST: "10.0.0.210"
  PVE_USER: "root@pam"
  PVE_PASSWORD: "yourpassword"
```

### Sidecar Container

```yaml
- name: pve-cpu-wait-exporter
  image: caglaryalcin/pve-cpu-wait-exporter:latest
  ports:
  - containerPort: 9222
  env:
  - name: PVE_HOST
    valueFrom:
      secretKeyRef:
        name: prometheus-proxmox-config
        key: PVE_HOST
  - name: PVE_USER
    valueFrom:
      secretKeyRef:
        name: prometheus-proxmox-config
        key: PVE_USER
  - name: PVE_PASSWORD
    valueFrom:
      secretKeyRef:
        name: prometheus-proxmox-config
        key: PVE_PASSWORD
```

### Prometheus Scrape Config

```yaml
- job_name: 'pve-cpu-wait'
  static_configs:
    - targets: ['prometheus-proxmox.default.svc:9222']
```

## Grafana Query

```promql
pve_cpu_wait_ratio{node=~"famas|mp5|mp9"}
```

Legend: `{{node}}`

## Thresholds

| Value | Status |
|-------|-------|
| < 0.05 | Normal |
| 0.05 - 0.10 | Warning |
| > 0.10 | Critical |
| > 0.20 | Severe — VM performance significantly degraded |
