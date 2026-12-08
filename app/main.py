from fastapi import FastAPI, HTTPException
from app.proxmox_client import Proxmox, Settings


app = FastAPI()

settings = Settings()
proxmox = Proxmox(settings)

@app.get("/")
def health_check():
    return {"status": "ok"}

@app.get("/nodes")
def liste_nodes():
    try:
        return proxmox.liste_nodes()
    except RuntimeError as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc)
        ) from exc


@app.get("/nodes/{node_name}/vms") #a faire en sorte d'afficher les VM que d'un noeud en particulier
def liste_vms_node(node_name):
    try:
        vms = proxmox.liste_vm()
        return {
            "node": node_name,
            "count": len(vms),
            "vms": vms
        }
    except RuntimeError as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc)
        ) from exc

@app.get("/vms/{vm_id}")
def vm(vm_id):
    try:
        return proxmox.get_vm(vm_id)
    except ValueError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        ) from exc
    except RuntimeError as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc)
        ) from exc

@app.get("/vms/{vm_id}/metrics")
def metric_global(vm_id):
    try:
        return {
            "cpu": proxmox.usage_cpu(vm_id),
            "ram": proxmox.usage_ram(vm_id),
            "disk": proxmox.usage_stockage(vm_id)
        }
    except ValueError as exc:
        raise HTTPException(
        status_code=400,
        detail=str(exc)
        ) from exc
    except RuntimeError as exc:
        raise HTTPException(
        status_code=502,
        detail=str(exc)
        ) from exc

@app.get("/vms/{vm_id}/metrics/cpu")
def metric_cpu(vm_id):
    try:
        return {
            "cpu": proxmox.usage_cpu(vm_id)
        }
    except ValueError as exc:
        raise HTTPException(
        status_code=400,
        detail=str(exc)
        ) from exc
    except RuntimeError as exc:
        raise HTTPException(
        status_code=502,
        detail=str(exc)
        ) from exc

@app.get("/vms/{vm_id}/metrics/ram")
def metric_ram(vm_id):
    try:
        return {
            "ram": proxmox.usage_ram(vm_id)
        }
    except ValueError as exc:
        raise HTTPException(
        status_code=400,
        detail=str(exc)
        ) from exc
    except RuntimeError as exc:
        raise HTTPException(
        status_code=502,
        detail=str(exc)
        ) from exc

@app.get("/vms/{vm_id}/metrics/disk")
def metric_stock(vm_id):
    try:
        return {
            "disk": proxmox.usage_stockage(vm_id)
        }
    except ValueError as exc:
        raise HTTPException(
        status_code=400,
        detail=str(exc)
        ) from exc
    except RuntimeError as exc:
        raise HTTPException(
        status_code=502,
        detail=str(exc)
        ) from exc