import requests
from pydantic_settings import BaseSettings, SettingsConfigDict

import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

class Settings(BaseSettings):
    proxmox_url: str
    proxmox_token_id: str
    proxmox_token_secret: str
    proxmox_verify_ssl: bool
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


class Proxmox:
    def __init__(self, settings: Settings):
        self.url = settings.proxmox_url + "/api2/json"
        self.verify_ssl = settings.proxmox_verify_ssl
        self.header = {
            "Authorization": (
                f"PVEAPIToken={settings.proxmox_token_id}="
                f"{settings.proxmox_token_secret}"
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
        return f"La VM {name} consomme {cpu_pourcent}% du CPU alloué"
    
    def usage_ram(self, name):
        vm = self.get_vm(name, state=True)
        mem = vm["mem"]
        maxmem = vm["maxmem"]
        if mem is None or maxmem is None or maxmem <= 0:
            raise ValueError(f"Information sur la ram indisponible, VM : {name}")
        ram_pourcent = round((mem / maxmem *100),2)
        return f"La VM {name} consomme {ram_pourcent}% de ram"

    def usage_stockage(self, name):
        vm = self.get_vm(name, state=True)
        total = round(vm["maxdisk"] / (1000 ** 3),2)
        now = round(vm["disk"] / (1000 ** 3),2)
        if total is None or now is None or total <= 0:
            raise ValueError(f"Information sur le stockage indisponible, VM : {name}")
        pourcent_disk = round((now / total *100), 2)
        return f"La VM {name} consomme {pourcent_disk}% du disque"

    def vm(self, name):
        vms = self.liste_vm()
        for vm in vms:
            if vm['name'] == name:
                return vm



settings = Settings()
test = Proxmox(settings)
print(test.get_status("serv-satis"))
# print(test.get_status("vitrine-prj"))
# print(test.usage_ram("ServMinecraft"))
# # print(test.usage_ram("vitrine-prj"))

# print(test.usage_stockage("serv-satis"))
# print(test.usage_cpu('serv-satis'))