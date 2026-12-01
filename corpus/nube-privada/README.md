---
tipo: guia
tema: virtualizacion
idioma: en
responsable: lmendoza
estado: vigente
proxima_revision: 2027-01-17
reemplazado_por:
---

# Private cloud project

The private cloud gives the operator's internal teams self-service virtual machines, networks and block storage, based on OpenStack.

## Platform

| Component | Version | Nodes |
|---|---|---|
| OpenStack | 2023.2 (Bobcat) | 3 controllers `pc-ctl01` to `pc-ctl03` |
| Compute (Nova, KVM) | — | 16 hosts `pc-cmp01` to `pc-cmp16` |
| Block storage (Cinder) | — | Backed by the storage project arrays |
| Service catalog database | PostgreSQL 15 | `pc-db01` |

The self-service portal is at `https://nube.interno`.

## Where to start

1. Read this document.
2. `aprovisionamiento-vm.md`: how a virtual machine is requested and created.
3. `base-de-datos-catalogo.md`: the service catalog database.
4. The latest `estado-AAAA-MM.md`: project status.

## Contacts

- Project lead: `lmendoza`.
- Headquarters: `dlee`.
