# cisco_templates.py

def build_base(ip, mask, interface, password=None):
    script = [
        "enable",
        "configure terminal",
        f"hostname Router_{interface.replace('/', '_')}"        
    ]

    if password:
        script.append("service password-encryption")  # <-- Ahora sí, condicionado al password
        script.extend([
            f"enable secret {password}", 
            "line console 0", 
            f"password {password}", 
            "login", 
            "exit"
        ])
    return script

def build_dhcp(pool_name, network, mask, gateway, dns=None):
    script = [
        f"ip dhcp excluded-address {gateway}",
        f"ip dhcp pool {pool_name}",
        f"network {network} {mask}",
        f"default-router {gateway}"
    ]
    if dns:
        script.append(f"dns-server {dns}")
    script.append("exit")
    return script

def build_ipv6(interface, ipv6_addr):
    return [
        "ipv6 unicast-routing",
        f"interface GigabitEthernet {interface}",
        f"ipv6 address {ipv6_addr}",
        "exit"
    ]

def build_interface_v4(interface, ip, mask, lan_name=None):
    script = [f"interface GigabitEthernet {interface}"]
    
    # SI EL USUARIO ESCRIBIÓ ALGO, SE AGREGA. SI ESTÁ VACÍO, SE IGNORA.
    if lan_name: 
        script.append(f"description LAN_{lan_name.upper().replace(' ', '_')}")
        
    script.extend([
        f"ip address {ip} {mask}",
        "no shutdown",
        "exit"
    ])
    return script

def build_ospf(process_id, network, wildcard, area):
    return [
        f"router ospf {process_id}",
        f"network {network} {wildcard} area {area}",
        "exit"
    ]  

def build_ssh(domain, user, password, key_size=1024):
    return [
        f"ip domain-name {domain}",
        f"username {user} secret {password}",
        f"crypto key generate rsa modulus {key_size}", # Genera la llave sin preguntar
        "ip ssh version 2",
        "line vty 0 4",
        "transport input ssh",  # Bloquea Telnet, solo permite SSH
        "login local",          # Usa la base de datos de usuarios local
        "exit"
    ] 



def build_multiple_interfaces(lista_interfaces):
    """
    lista_interfaces será una lista de diccionarios, ej:
    [
        {"int": "0/0", "ip": "192.168.1.1", "mask": "255.255.255.0", "lan": "Ventas"},
        {"int": "0/1", "ip": "10.0.0.1", "mask": "255.255.255.252", "lan": "Enlace_R2"}
    ]
    """
    script = []
    for i in lista_interfaces:
        if i["ip"] and i["mask"] and i["int"]:
            script.append(f"interface GigabitEthernet {i['int']}")
            if i["lan"]:
                script.append(f"description LAN_{i['lan'].upper().replace(' ', '_')}")
            script.extend([
                f"ip address {i['ip']} {i['mask']}",
                "no shutdown",
                "exit"
            ])
    return script