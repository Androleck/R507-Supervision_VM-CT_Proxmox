import requests
from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict

import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

class ClusterConfig(BaseModel):
     url: str
     token_id: str
     token_secret: str
     verify_ssl: bool = False

class Settings(BaseSettings):
    proxmox_clusters: dict[str, ClusterConfig]
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


class Proxmox:
    def __init__(self, settings: ClusterConfig):
        self.url = settings.url + "/api2/json"
        self.verify_ssl = settings.verify_ssl
        self.header = {
            "Authorization": (
                f"PVEAPIToken={settings.token_id}="
                f"{settings.token_secret}"
            )
        }

    def get(self, path: str, params : dict| None = None):
        try:
            rep = requests.get(self.url+path, headers=self.header, params=params, verify=self.verify_ssl, timeout=10)
            rep.raise_for_status()
            result = rep.json()
            if "data" not in result:
                raise RuntimeError("La réponse Proxmox ne contient pas de données.")
            return result['data']

        except requests.RequestException as exc:
            raise RuntimeError(f"Erreur de communication avec le Proxmox : {exc}")
        except ValueError:
            raise RuntimeError("Réponse au format non attendu")

    def liste_vm(self):
            return self.get("/cluster/resources", params={"type": "vm"})
    
    def get_vm(self, vm_id, state:bool = False):
        vms = self.liste_vm()
        for vm in vms:
            if vm['name'] == vm_id:
                if state == True:
                            if self.get_status(vm_id) != "running":
                                raise ValueError(f"La VM {vm_id} n'est pas en fonctionnement")
                return vm
        
            
        raise ValueError(f"VM {vm_id} non présente sur le pve")
    
    def get_status(self, id):
        vm = self.get_vm(id)
        return vm["status"]
    
    def liste_nodes(self):
        return self.get("/nodes")
    
    def usage_cpu(self, name):
        vm = self.get_vm(name, state=True)
        cpu_vm = vm['cpu']
        cpu_pourcent = round(cpu_vm * 100,2)
        if cpu_vm is None:
            raise ValueError(f"Information sur le CPU indisponible, VM : {name}")
        return cpu_pourcent
    
    def usage_ram(self, name):
        vm = self.get_vm(name, state=True)
        mem = vm["mem"]
        maxmem = vm["maxmem"]
        if mem is None or maxmem is None or maxmem <= 0:
            raise ValueError(f"Information sur la ram indisponible, VM : {name}")
        ram_pourcent = round((mem / maxmem *100),2)
        return ram_pourcent

    def usage_stockage(self, name):
        vm = self.get_vm(name, state=True)
        total = round(vm["maxdisk"] / (1000 ** 3),2)
        now = round(vm["disk"] / (1000 ** 3),2)
        if total is None or now is None or total <= 0:
            raise ValueError(f"Information sur le stockage indisponible, VM : {name}")
        pourcent_disk = round((now / total *100), 2)
        return pourcent_disk

