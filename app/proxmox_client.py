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
            rep = requests.get(self.url+path, headers=self.header, params=params, verify=self.verify_ssl)
            if rep.status_code == 200:
                result = rep.json()
                return result["data"]
            else:
                return f"Erreur de communication : {rep.status_code}"

        except requests.RequestException:
            return "Erreur de communication avec le Proxmox"
        except ValueError:
            return "Réponse au format non attendu"
        
    def liste_nodes(self):
        return self.get("/nodes")
    def liste_vm(self):
        return self.get("/cluster/resources", params={"type": "vm"})
    def usage_cpu(self, name):
        node = self.get("/nodes")
        cpu_total = node[0]['maxcpu']
        vms = self.get("/cluster/resources")
        for vm in vms:
            if vm['name'] == name:
                if vm['status'] != "running":
                    raise ValueError ("La VM n'est pas en fonctionnement")
                cpu_vm = vm['cpu']
                cpu_max = vm['maxcpu']
                cpu_pourcent = cpu_vm * cpu_total / cpu_max *100
                return cpu_pourcent
    def vm(self, name):
        vms = self.liste_vm()
        for vm in vms:
            if vm['name'] == name:
                return vm



settings = Settings()
test = Proxmox(settings)

# vms = test.liste_vm()
# for vm in vms:
#     name = vm['name']
#     print(f"La vm {name} utilise : {test.usage_cpu(name):.2f}% du CPU")

print(f"La vm {"ServMinecraft"} utilise : {test.usage_cpu("ServMinecraft"):.2f}% du CPU")

print(f"La vm {"vitrine-prj"} utilise : {test.usage_cpu("vitrine-prj"):.2f}% du CPU")

# print(test.vm("vitrine-prj"))