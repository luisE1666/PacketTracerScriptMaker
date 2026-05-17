# 🚀 Cisco IOS Network Automation Tool

Una potente aplicación de escritorio desarrollada en **Python** y **Tkinter** diseñada para automatizar la generación de scripts de configuración para routers y switches Cisco. Esta herramienta permite a ingenieros de redes y analistas de SecOps acelerar el despliegue de infraestructuras mediante una interfaz gráfica modular y una matriz multienlace inteligente.

## 🌟 Características Clave

* **Matriz Multienlace Dinámica:** Permite configurar hasta 3 interfaces de red de manera simultánea en una sola ejecución, validando campos vacíos de forma automática.
* **Arquitectura Modular:** Separación estricta entre la lógica de la interfaz gráfica (`gui_automation.py`) y el motor de plantillas de red (`cisco_templates.py`).
* **Seguridad por Diseño (SecOps):** Implementación condicional de cifrado de contraseñas globales (`service password-encryption`) y almacenamiento seguro de credenciales con `enable secret`.
* **Automatización de Capa 3 e IPAM:** * Generación inteligente de pools DHCP con exclusión automática de gateways.
  * Soporte para direccionamiento IPv6.
  * Cálculo automático de máscaras Wildcard para configuraciones de enrutamiento dinámico **OSPF (Área 0)**.
* **Acceso Remoto Seguro:** Módulo integrado para el aprovisionamiento de SSH con llaves RSA personalizadas.

## 🛠️ Arquitectura del Proyecto

El software se compone de los siguientes módulos principales:

```text
├── cisco_templates.py   # Motor de plantillas y lógica de comandos Cisco IOS
├── gui_automation.py    # Interfaz gráfica de usuario (GUI) en Tkinter y lógica de captura
├── .gitignore           # Exclusión de archivos basura de Python e IDEs
└── README.md            # Documentación del proyecto