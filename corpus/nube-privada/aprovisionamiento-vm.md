---
tipo: guia
tema: virtualizacion
idioma: en
responsable: lmendoza
estado: vigente
proxima_revision: 2027-04-02
reemplazado_por:
---

# Provisioning a virtual machine

How to create a virtual machine in the private cloud for an internal team.

## Request

- The team opens a ticket with the flavor, the image, the network and the project (tenant).
- Requests above 16 vCPU or 64 GB of RAM need approval from the project lead.

## Flavors

| Flavor | vCPU | RAM | Disk |
|---|---|---|---|
| `m1.small` | 2 | 4 GB | 40 GB |
| `m1.medium` | 4 | 8 GB | 80 GB |
| `m1.large` | 8 | 32 GB | 160 GB |
| `m1.xlarge` | 16 | 64 GB | 320 GB |

## Steps

1. Check that the tenant has enough quota:

   ```bash
   openstack quota show <tenant>
   ```

2. Create the virtual machine:

   ```bash
   openstack server create --flavor m1.medium --image rocky-9 \
     --network red-interna --key-name <key> --security-group base <name>
   ```

3. If the team needs a public address inside the corporate network, assign a floating IP from the `corp` pool.
4. Wait for the status `ACTIVE` with `openstack server show <name>` and send the access details in the ticket.

## Quotas

Default quota per tenant: 40 vCPU, 160 GB of RAM, 10 floating IPs and 2 TB of block storage. Raising a quota needs a ticket approved by the project lead.

## Common errors

- `No valid host was found`: there is no compute host with enough free resources; try a smaller flavor or ask for capacity.
- The virtual machine has no network: the security group `base` was not added.
