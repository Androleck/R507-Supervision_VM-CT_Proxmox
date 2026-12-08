from fastapi import FastAPI, HTTPException
from app.proxmox_client import Proxmox, Settings

from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException

from app.proxmox_client import Proxmox, Settings
from app.database import create_db_and_tables
from app.models import Metric

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield

app = FastAPI()

settings = Settings()

proxmox_clients = {
    name: Proxmox(config)
    for name, config in settings.proxmox_clusters.items()
}


def get_proxmox(cluster_name: str) -> Proxmox:
    client = proxmox_clients.get(cluster_name)

    if client is None:
        raise HTTPException(
            status_code=404,
            detail=f"Cluster '{cluster_name}' inconnu."
        )

    return client

@app.get("/")
def health_check():
    return {"status": "ok"}

@app.get("/cluster")
def liste_nodes():
    try:
        return list(proxmox_clients.keys())
    except RuntimeError as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc)
        ) from exc


@app.get("/cluster/{cluster_name}/vms")
def liste_vms_node(cluster_name):
    proxmox = get_proxmox(cluster_name)
    try:
        vms = proxmox.liste_vm()
        return {
            "node": cluster_name,
            "count": len(vms),
            "vms": vms
        }
    except RuntimeError as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc)
        ) from exc

@app.get("/cluster/{cluster_name}/vms/{vm_id}")
def vm(cluster_name, vm_id):
    proxmox = get_proxmox(cluster_name)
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

@app.get("/cluster/{cluster_name}/vms/{vm_id}/metrics")
def metric_global(cluster_name, vm_id):
    proxmox = get_proxmox(cluster_name)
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

@app.get("/cluster/{cluster_name}/vms/{vm_id}/metrics/cpu")
def metric_cpu(cluster_name, vm_id):
    proxmox = get_proxmox(cluster_name)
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

@app.get("/cluster/{cluster_name}/vms/{vm_id}/metrics/ram")
def metric_ram(cluster_name, vm_id):
    proxmox = get_proxmox(cluster_name)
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

@app.get("/cluster/{cluster_name}/vms/{vm_id}/metrics/disk")
def metric_stock(cluster_name, vm_id):
    proxmox = get_proxmox(cluster_name)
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