# gui_automation.py
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import cisco_templates as cisco  

def generar_script():
    # 1. Captura Base (Actualizado para leer la Fila 1 de la tabla)
    ip_r1 = entry_ip1.get().strip()
    mask_r1 = entry_mask1.get().strip()
    int_r1 = entry_int1.get().strip()
    pass_r = entry_pass.get().strip()
    
    hostname_r = entry_hostname.get().strip()
    
    # Validación: Al menos la primera interfaz debe tener datos
    if not ip_r1 or not mask_r1 or not int_r1:
        messagebox.showerror("Error", "Completa los campos de la primera interfaz en la pestaña Base.")
        return

    # 2. Ensamblaje modular del script
    lineas_script = []
    
    # Genera la configuración básica del equipo usando la interfaz 1
    lineas_script.extend(cisco.build_base(ip_r1, mask_r1, int_r1, pass_r))

    if hostname_r:
        for idx, linea in enumerate(lineas_script):
            if linea.startswith("hostname"):
                lineas_script[idx] = f"hostname {hostname_r.upper().replace(' ', '_')}"
    else:
        lineas_script = [linea for linea in lineas_script if not linea.startswith("hostname")]
        
    # 3. Matriz de interfaces (PROCESA LAS 3 FILAS AUTOMÁTICAMENTE)
    interfaces_a_procesar = [
        {"int": entry_int1.get().strip(), "ip": entry_ip1.get().strip(), "mask": entry_mask1.get().strip(), "lan": entry_lan1.get().strip()},
        {"int": entry_int2.get().strip(), "ip": entry_ip2.get().strip(), "mask": entry_mask2.get().strip(), "lan": entry_lan2.get().strip()},
        {"int": entry_int3.get().strip(), "ip": entry_ip3.get().strip(), "mask": entry_mask3.get().strip(), "lan": entry_lan3.get().strip()}
    ]

    lineas_script.extend(cisco.build_multiple_interfaces(interfaces_a_procesar))

    # Módulo DHCP (Corregido ip_r por ip_r1)
    if var_dhcp.get():
        lineas_script.extend(cisco.build_dhcp(
            entry_pool.get().strip(),
            entry_net_dhcp.get().strip(),
            entry_mask_dhcp.get().strip(),
            ip_r1,  # <-- CAMBIO: Aquí usamos la IP de la fila 1
            entry_dns_dhcp.get().strip()
        ))
        
    # Módulo IPv6 (Corregido int_r por int_r1)
    if var_ipv6.get() and entry_ip6.get().strip():
        lineas_script.extend(cisco.build_ipv6(int_r1, entry_ip6.get().strip())) # <-- CAMBIO: Usamos int_r1
        
    # ❌ (Aquí borramos el segundo bloque duplicado de interfaces que tenías)
    
    # Módulo OSPF
    if var_ospf.get():
        lineas_script.extend(cisco.build_ospf(
            entry_ospf_id.get().strip(),
            entry_net_ospf.get().strip(),
            entry_wildcard.get().strip(),
            entry_area.get().strip()
        ))

    # Módulo SSH
    if var_ssh.get():
        domain = entry_domain.get().strip()
        u_ssh = entry_user_ssh.get().strip()
        p_ssh = entry_pass_ssh.get().strip()
        rsa = entry_rsa.get().strip()
        
        if domain and u_ssh and p_ssh:
            lineas_script.extend(cisco.build_ssh(domain, u_ssh, p_ssh, rsa))
        
    # Cierre de comandos
    lineas_script.extend(["end", "write memory"])
    
    # Render en pantalla
    txt_resultado.delete("1.0", tk.END)
    txt_resultado.insert(tk.END, "\n".join(lineas_script))




def guardar_archivo():
    contenido = txt_resultado.get("1.0", tk.END).strip()
    if not contenido: return
    archivo = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text Files", "*.txt")])
    if archivo:
        with open(archivo, "w") as f: f.write(contenido)
        messagebox.showinfo("Éxito", "Script guardado.")

# --- DISEÑO DE LA INTERFAZ ---
root = tk.Tk()
root.title("Cisco Script Generator (Modular) v2.1")
root.geometry("750x650")

notebook = ttk.Notebook(root)
notebook.pack(pady=10, fill='both', expand=True)

# PESTAÑA 1: BASE

tab_base = ttk.Frame(notebook)
notebook.add(tab_base, text="1. Base")

# --- BLOQUE GLOBAL ---
tk.Label(tab_base, text="Nombre del Router (Hostname):").grid(row=0, column=0, pady=5, sticky="w")
entry_hostname = tk.Entry(tab_base, width=20)
entry_hostname.grid(row=0, column=1, pady=5)

tk.Label(tab_base, text="Contraseña Enable:").grid(row=0, column=2, pady=5, padx=5, sticky="w")
entry_pass = tk.Entry(tab_base, width=15, show="*")
entry_pass.grid(row=0, column=3, pady=5)

# --- ENCABEZADOS DE TABLA ---
tk.Label(tab_base, text="Interfaz", font=("Arial", 9, "bold")).grid(row=1, column=0, pady=5)
tk.Label(tab_base, text="Dirección IP", font=("Arial", 9, "bold")).grid(row=1, column=1, pady=5)
tk.Label(tab_base, text="Máscara Subred", font=("Arial", 9, "bold")).grid(row=1, column=2, pady=5)
tk.Label(tab_base, text="Nombre LAN / Descripción", font=("Arial", 9, "bold")).grid(row=1, column=3, pady=5)

# FILA 1 (G0/0 por defecto)
entry_int1 = tk.Entry(tab_base, width=8); entry_int1.insert(0, "0/0"); entry_int1.grid(row=2, column=0, pady=2)
entry_ip1 = tk.Entry(tab_base, width=18); entry_ip1.insert(0, "192.168.1.1"); entry_ip1.grid(row=2, column=1, pady=2)
entry_mask1 = tk.Entry(tab_base, width=18); entry_mask1.insert(0, "255.255.255.0"); entry_mask1.grid(row=2, column=2, pady=2)
entry_lan1 = tk.Entry(tab_base, width=18); entry_lan1.insert(0, "LAN_Uno"); entry_lan1.grid(row=2, column=3, pady=2)

# FILA 2 (Opcional, vacía por defecto)
entry_int2 = tk.Entry(tab_base, width=8); entry_int2.insert(0, "0/1"); entry_int2.grid(row=3, column=0, pady=2)
entry_ip2 = tk.Entry(tab_base, width=18); entry_ip2.grid(row=3, column=1, pady=2)
entry_mask2 = tk.Entry(tab_base, width=18); entry_mask2.grid(row=3, column=2, pady=2)
entry_lan2 = tk.Entry(tab_base, width=18); entry_grid = entry_lan2.grid(row=3, column=3, pady=2)

# FILA 3 (Opcional, vacía por defecto)
entry_int3 = tk.Entry(tab_base, width=8); entry_int3.insert(0, "0/2"); entry_int3.grid(row=4, column=0, pady=2)
entry_ip3 = tk.Entry(tab_base, width=18); entry_ip3.grid(row=4, column=1, pady=2)
entry_mask3 = tk.Entry(tab_base, width=18); entry_mask3.grid(row=4, column=2, pady=2)
entry_lan3 = tk.Entry(tab_base, width=18); entry_lan3.grid(row=4, column=3, pady=2)






# PESTAÑA 2: DHCP
tab_dhcp = ttk.Frame(notebook)
notebook.add(tab_dhcp, text="2. DHCP")
var_dhcp = tk.BooleanVar()
tk.Checkbutton(tab_dhcp, text="Activar Pool DHCP", variable=var_dhcp, font=("Arial", 10, "bold")).pack(pady=5)
tk.Label(tab_dhcp, text="Nombre del Pool:").pack()
entry_pool = tk.Entry(tab_dhcp, width=30); entry_pool.insert(0, "LAN_PRINCIPAL"); entry_pool.pack()
tk.Label(tab_dhcp, text="Red DHCP (Ej: 192.168.1.0):").pack()
entry_net_dhcp = tk.Entry(tab_dhcp, width=30); entry_net_dhcp.insert(0, "192.168.1.0"); entry_net_dhcp.pack()
tk.Label(tab_dhcp, text="Máscara de Red:").pack()
entry_mask_dhcp = tk.Entry(tab_dhcp, width=30); entry_mask_dhcp.insert(0, "255.255.255.0"); entry_mask_dhcp.pack()
tk.Label(tab_dhcp, text="DNS Server:").pack()
entry_dns_dhcp = tk.Entry(tab_dhcp, width=30); entry_dns_dhcp.insert(0, "8.8.8.8"); entry_dns_dhcp.pack()

# PESTAÑA 3: IPV6
tab_ipv6 = ttk.Frame(notebook)
notebook.add(tab_ipv6, text="3. IPv6")
var_ipv6 = tk.BooleanVar()
tk.Checkbutton(tab_ipv6, text="Activar Direccionamiento IPv6", variable=var_ipv6, font=("Arial", 10, "bold")).pack(pady=5)
tk.Label(tab_ipv6, text="Dirección IPv6 Global (Ej: 2001:db8:acad::1/64):").pack()
entry_ip6 = tk.Entry(tab_ipv6, width=40); entry_ip6.insert(0, "2001:db8:acad::1/64"); entry_ip6.pack()

# PESTAÑA 4: OSPF
tab_ospf = ttk.Frame(notebook)
notebook.add(tab_ospf, text="4. OSPF")
var_ospf = tk.BooleanVar()
tk.Checkbutton(tab_ospf, text="Activar Enrutamiento OSPF", variable=var_ospf, font=("Arial", 10, "bold")).pack(pady=5)
tk.Label(tab_ospf, text="ID de Proceso OSPF:").pack()
entry_ospf_id = tk.Entry(tab_ospf, width=10); entry_ospf_id.insert(0, "1"); entry_ospf_id.pack()
tk.Label(tab_ospf, text="Red a declarar:").pack()
entry_net_ospf = tk.Entry(tab_ospf, width=30); entry_net_ospf.insert(0, "192.168.1.0"); entry_net_ospf.pack()
tk.Label(tab_ospf, text="Máscara Wildcard:").pack()
entry_wildcard = tk.Entry(tab_ospf, width=30); entry_wildcard.insert(0, "0.0.0.255"); entry_wildcard.pack()
tk.Label(tab_ospf, text="Área OSPF:").pack()
entry_area = tk.Entry(tab_ospf, width=10); entry_area.insert(0, "0"); entry_area.pack()


# PESTAÑA 5: SSH
tab_ssh = ttk.Frame(notebook)
notebook.add(tab_ssh, text="5. SSH")
var_ssh = tk.BooleanVar()
tk.Checkbutton(tab_ssh, text="Activar Acceso SSH (VTY)", variable=var_ssh, font=("Arial", 10, "bold")).pack(pady=5)
tk.Label(tab_ssh, text="Nombre de Dominio (Ej: miempresa.com):").pack()
entry_domain = tk.Entry(tab_ssh, width=30); entry_domain.insert(0, "redes.local"); entry_domain.pack()
tk.Label(tab_ssh, text="Usuario Local:").pack()
entry_user_ssh = tk.Entry(tab_ssh, width=30); entry_user_ssh.insert(0, "admin"); entry_user_ssh.pack()
tk.Label(tab_ssh, text="Password SSH:").pack()
entry_pass_ssh = tk.Entry(tab_ssh, width=30, show="*"); entry_pass_ssh.pack()
tk.Label(tab_ssh, text="Tamaño de Llave RSA (Min 1024):").pack()
entry_rsa = tk.Entry(tab_ssh, width=10); entry_rsa.insert(0, "1024"); entry_rsa.pack()



# BOTÓN DE GENERACIÓN Y SALIDA
btn_generar = tk.Button(root, text="🚀 Generar Configuración Completa", command=generar_script, bg="#4CAF50", fg="white", font=("Arial", 11, "bold"))
btn_generar.pack(pady=5)

txt_resultado = tk.Text(root, width=75, height=18, font=("Consolas", 10))
txt_resultado.pack(pady=5, padx=10)

btn_guardar = tk.Button(root, text="💾 Guardar Script (.txt)", command=guardar_archivo)
btn_guardar.pack(pady=10)

root.mainloop()