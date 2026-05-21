# cisco_templates.py

def cidr_a_mascara(cidr_input):
    """
    Convierte una notación CIDR (ej: '24' o '/24') a máscara tradicional (255.255.255.0)
    """
    try:
        # Limpiamos el texto por si el usuario escribe el "/" por costumbre
        cidr_str = str(cidr_input).replace("/", "").strip()
        cidr = int(cidr_str)
        
        # Validación de rango válido para IPv4
        if not (0 <= cidr <= 32):
            return "255.255.255.0" # Por defecto si meten un dato loco
            
        # Truco de bits: calculamos el valor binario y lo partimos en 4 octetos
        bits = (0xFFFFFFFF << (32 - cidr)) & 0xFFFFFFFF
        octetos = [
            str((bits >> 24) & 0xFF),
            str((bits >> 16) & 0xFF),
            str((bits >> 8) & 0xFF),
            str(bits & 0xFF)
        ]
        return ".".join(octetos)
    except:
        return "255.255.255.0"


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


def build_dhcp_automatico(interfaces):
    lineas = []
    contador_lan = 1 # Por si el usuario no pone descripción, numerar las LANs
    
    for inter in interfaces:
        ip = inter.get("ip")
        mask = inter.get("mask")
        desc = inter.get("desc") or ""
        
        if ip and mask:
            # 🛑 REGLA 1: Si es máscara /30 (255.255.255.252), ignoramos el DHCP
            if mask.strip() == "255.255.255.252":
                continue # Pasa a la siguiente interfaz de la tabla
                
            try:
                # Calculamos la ID de red usando operaciones de bits
                ip_octetos = [int(x) for x in ip.split('.')]
                mask_octetos = [int(x) for x in mask.split('.')]
                red_octetos = [str(ip_octetos[i] & mask_octetos[i]) for i in range(4)]
                linea_red = ".".join(red_octetos)
                
                # 🏷️ REGLA 2: Automatizar el nombre del Pool basado en la descripción
                if desc.strip():
                    # Reemplaza espacios por guiones bajos y pasa todo a MAYÚSCULAS
                    nombre_pool = f"{desc.strip().replace(' ', '_').upper()}_POOL"
                else:
                    nombre_pool = f"LAN_{contador_lan}_POOL"
                    contador_lan += 1
                
                # Armamos el bloque de comandos de Cisco IOS
                lineas.append(f"ip dhcp excluded-address {ip}")
                lineas.append(f"ip dhcp pool {nombre_pool}")
                lineas.append(f" network {linea_red} {mask}")
                lineas.append(f" default-router {ip}")
                lineas.append(f" dns-server 8.8.8.8")
                lineas.append("exit")
                lineas.append("!")
            except:
                pass
                
    return lineas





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

def build_ospf_automatico(interfaces, ospf_id, area):
    """
    Recibe la lista de interfaces activas, calcula su red/wildcard
    y genera los comandos de OSPF automáticamente.
    """
    lineas = [f"router ospf {ospf_id}"]
    redes_procesadas = set() # Para evitar duplicar comandos si hay redes iguales

    for inter in interfaces:
        ip = inter.get("ip")
        mask = inter.get("mask")
        
        # Si la fila tiene IP y Máscara, calculamos
        if ip and mask:
            try:
                # 1. Separar los octetos en listas de números
                ip_octetos = [int(x) for x in ip.split('.')]
                mask_octetos = [int(x) for x in mask.split('.')]
                
                # 2. Calcular la red haciendo una operación AND lógica entre IP y Máscara
                red_octetos = [str(ip_octetos[i] & mask_octetos[i]) for i in range(4)]
                linea_red = ".".join(red_octetos)
                
                # 3. Calcular la Wildcard restando cada octeto de 255
                wildcard_octetos = [str(255 - mask_octetos[i]) for i in range(4)]
                linea_wildcard = ".".join(wildcard_octetos)
                
                # Formar el comando de Cisco
                comando_network = f" network {linea_red} {linea_wildcard} area {area}"
                
                # Si no hemos agregado esta red antes, la metemos al script
                if comando_network not in redes_procesadas:
                    lineas.append(comando_network)
                    redes_procesadas.add(comando_network)
            except:
                # Si el usuario escribió algo mal (le falta un punto, etc.), ignoramos esa fila
                pass
                
    lineas.append("exit")
    
    # Si solo quedó "router ospf 1" y "exit" (porque no había IPs), devolvemos lista vacía
    if len(lineas) <= 2:
        return []
        
    return lineas