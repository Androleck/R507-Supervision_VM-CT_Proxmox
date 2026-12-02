# R507-Cazorla_Kylian-Supervision_VM-CT_Proxmox
Projet DevCloud : développement d'une application Python orientée objet permettant de superviser les machines virtuelles et les conteneurs d'un environnement Proxmox.

# Objectif

L’objectif du projet est de développer un outil de supervision des machines virtuelles et des conteneurs au sein d’un environnement Proxmox.

L’application devra permettre de centraliser les informations importantes sur les ressources supervisées, de consulter leur état et de suivre leurs performances à travers une API REST.

# Fonctionnalités

- **Vérification du fonctionnement de l’application :** vérifier que l’API est opérationnelle.
- **Inventaire des environnements et des nœuds Proxmox configurés :** récupérer les informations relatives aux environnements et aux nœuds supervisés.
- **Inventaire des ressources :** lister les machines virtuelles et les conteneurs, avec leur identifiant, leur nom et leur état.
- **Consultation des métriques :** récupérer les indicateurs disponibles d’une ressource, notamment l’utilisation du processeur (CPU) et de la mémoire vive (RAM).

# Technologies utilisées

| Technologie | Raison de l’utilisation |
|---|---|
| **Python** | Langage principal utilisé pour développer l’application et gérer la logique de supervision. |
| **FastAPI** | Permet de développer l’API REST et de mettre à disposition les fonctionnalités de supervision via des endpoints HTTP. |
| **Pydantic** | Permet de valider, structurer et sérialiser les données échangées par l’API. |
| **SQLModel** | Permet de modéliser les données et de faciliter leur stockage dans une base de données, notamment pour conserver les informations collectées. |
| **Docker** | Permet de conteneuriser l’application et de faciliter son déploiement dans un environnement reproductible. |
| **Git** | Permet de versionner le code source, de suivre les modifications et de conserver l’historique du développement. |
| **asyncio** | Permet d’exécuter plusieurs opérations de collecte de manière asynchrone, afin de faciliter la supervision de plusieurs ressources ou environnements. |
| **JWT (envisageable)** | Pourrait permettre d’authentifier les utilisateurs et de sécuriser l’accès aux endpoints de l’API. Cette technologie sera ajoutée si une authentification est nécessaire. |
