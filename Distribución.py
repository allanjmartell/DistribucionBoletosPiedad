import math
import csv

def leer_archivo_tab(nombre_archivo):
    datos = []
    try:
        with open(nombre_archivo, 'r', encoding='utf-8') as archivo:
            for linea in archivo:
                # Quita saltos de línea y separa por tabulaciones
                campos = linea.strip().split('\t')
                datos.append(campos)
            datos.pop(0)
        return datos
    except FileNotFoundError:
        print(f"El archivo '{nombre_archivo}' no se encontró.")
        return []
    except Exception as e:
        print(f"Ocurrió un error al leer el archivo: {e}")
        return []

def calcular_blocks(datos):
    archivo_nuevo = 'PrimerBase.csv'
    nuevo_encabezado = ["Folio", "Sucursal", "FolioIni", "FolioFin", "CantidadxBlock",
                        "CantidadTotal", "Block", "TotalBlocks", "BanderaBlock"]
    
    folio_actual = 1  # Folio global acumulado
    contador_fila = 1

    with open(archivo_nuevo, mode='w', newline='', encoding='utf-8') as archivo_salida:
        escritor = csv.writer(archivo_salida)
        escritor.writerow(nuevo_encabezado)

        for i in range(len(datos)):
            sucursal = datos[i][0]
            total = int(datos[i][1])
            total_blocks = math.ceil(total / 100)

            for block_index in range(1, total_blocks + 1):
                # Calcular cantidad de claves en este bloque
                if block_index < total_blocks:
                    cantidad_block = 100
                else:
                    cantidad_block = total - 100 * (total_blocks - 1)

                folio_ini = folio_actual
                folio_fin = folio_ini + cantidad_block - 1

                bandera_block = True  # Siempre es True al final de un bloque

                # Formato de texto tipo: "2 de 5"
                block_str = f"{block_index} de {total_blocks}"

                fila = [
                    contador_fila,        # Folio
                    sucursal,
                    folio_ini,            # FolioIni
                    folio_fin,            # FolioFin
                    cantidad_block,       # CantidadxBlock
                    total,                # CantidadTotal (total claves para esta sucursal)
                    block_str,            # Block (ej: "1 de 3")
                    total_blocks,         # TotalBlocks
                    bandera_block         # BanderBlock
                ]

                escritor.writerow(fila)
                contador_fila += 1
                folio_actual = folio_fin + 1  # Avanza al siguiente folio

def distribuir_blocks_consecutivos_balanceados(
    archivo_entrada='PrimerBase.csv',
    archivo_salida='BlocksDistribuidos.csv',
    cavidades_totales=9
):
    import csv

    with open(archivo_entrada, mode='r', encoding='utf-8') as entrada:
        lector = csv.DictReader(entrada)
        blocks = list(lector)

    cantidades = [int(b["CantidadxBlock"]) for b in blocks]
    total_claves = sum(cantidades)

    # Límite base inicial
    limite_base = total_claves // cavidades_totales

    # Repetimos hasta asignar todos los blocks
    while True:
        cavidades = [[] for _ in range(cavidades_totales)]
        bloque_index = 0
        limite_final = 0  # límite ajustado según cavidad 1

        # Paso 1: Cavidad 1 (puede exceder límite base para completar blocks)
        suma_claves = 0
        while bloque_index < len(blocks):
            block = blocks[bloque_index]
            cantidad = int(block["CantidadxBlock"])

            if suma_claves + cantidad <= limite_base or suma_claves == 0:
                cavidades[0].append(block)
                suma_claves += cantidad
                bloque_index += 1
            else:
                # Block que hace que se pase → aún se mete
                cavidades[0].append(block)
                suma_claves += cantidad
                bloque_index += 1
                break

        limite_final = suma_claves

        # Paso 2: Cavidades 2 a 9 (respetan límite_final estrictamente)
        for cavidad_actual in range(1, cavidades_totales):
            suma_claves = 0
            while bloque_index < len(blocks):
                block = blocks[bloque_index]
                cantidad = int(block["CantidadxBlock"])
                if suma_claves + cantidad <= limite_final:
                    cavidades[cavidad_actual].append(block)
                    suma_claves += cantidad
                    bloque_index += 1
                else:
                    break

        # ¿Todos los blocks fueron asignados?
        total_asignados = sum(len(c) for c in cavidades)
        if total_asignados == len(blocks):
            break  # ✅ Terminar: todo asignado correctamente

        # ❌ Si faltan blocks → aumentar límite agregando 1 block más a cavidad 1
        siguiente_bloque = len(cavidades[0])
        if siguiente_bloque < len(blocks):
            extra_block = blocks[siguiente_bloque]
            limite_base += int(extra_block["CantidadxBlock"])
        else:
            print("❌ Error: no se pudo expandir cavidad 1 correctamente.")
            break

    # Construir salida final
    encabezado = list(blocks[0].keys()) + ["Cavidad"]
    salida_final = []

    for num, grupo in enumerate(cavidades, start=1):
        for block in grupo:
            caratula = {
                "Folio": "",
                "Sucursal": f"SUCURSAL {block['Sucursal']}",
                "FolioIni": "",
                "FolioFin": "",
                "CantidadxBlock": block["CantidadxBlock"],
                "CantidadTotal": block["CantidadTotal"],
                "Block": block["Block"],
                "TotalBlocks": block["TotalBlocks"],
                "BanderaBlock": "",
                "Cavidad": num
            }

            block["Cavidad"] = num
            salida_final.append(caratula)
            salida_final.append(block)

    # Escribir CSV final
    with open(archivo_salida, mode='w', newline='', encoding='utf-8') as salida:
        escritor = csv.DictWriter(salida, fieldnames=encabezado)
        escritor.writeheader()
        for fila in salida_final:
            escritor.writerow(fila)

    # Resumen
    print(f"\n📊 Distribución final (límite real por cavidad: {limite_final} claves)")
    for i, grupo in enumerate(cavidades, start=1):
        suma = sum(int(b["CantidadxBlock"]) for b in grupo)
        print(f"  Cavidad {i}: {len(grupo)} blocks, {suma} claves")

    print(f"\n✅ Archivo generado: {archivo_salida}")



def claves(blocks_file,claves_file,salida_file, salida_clavexsuc):

    # Leer blocks
    with open(blocks_file, encoding='utf-8') as f_blocks:
        lector_blocks = csv.DictReader(f_blocks)
        blocks = list(lector_blocks)

    # Leer claves desde BD Claves.txt
    with open(claves_file, encoding='utf-8') as f_claves:
        lector_claves = csv.DictReader(f_claves, delimiter='\t')
        claves = [row['Clave'] for row in lector_claves]

    # Preparar cavidades: cada cavidad es una lista de filas tipo dict con claves/sucursal/bloc
    cavidades = {i: [] for i in range(1, 10)}
    indice_clave = 0

    for block in blocks:
        cantidad_str = block.get("CantidadxBlock", "").strip()
        bandera = block.get("BanderaBlock","").strip()
        cavidad_str = block.get("Cavidad", "").strip()

        if not cavidad_str.isdigit():
            continue
        cavidad = int(cavidad_str)

        # Si es carátula: insertar los valores en una fila especial
        if bandera == '':#cantidad_str == '':
            fila = {
                "clave": "",
                "sucursal": block.get("Sucursal", "").strip(),
                "bloc": "Cantidad: " + cantidad_str + " pzas. Block: " + block.get("Block", "").strip(),
                "portada": "CARATULA"
            }
            cavidades[cavidad].append(fila)
            continue

        if not cantidad_str.isdigit():
            continue

        cantidad = int(cantidad_str)
        claves_block = claves[indice_clave : indice_clave + cantidad]
        indice_clave += cantidad

        for clave in claves_block:
            fila = {"clave": clave, "sucursal": "", "bloc": "", "portada": ""}
            cavidades[cavidad].append(fila)

    # Determinar cuántas filas se van a escribir
    max_filas = max(len(lista) for lista in cavidades.values())

    # Encabezados ordenados: primero Clave, luego Sucursal, luego Bloc
    encabezados = (
        [f"Clave{i}" for i in range(1, 10)] +
        [f"Sucursal{i}" for i in range(1, 10)] +
        [f"Bloc{i}" for i in range(1, 10)] + 
        [f"Caratula{i}" for i in range(1, 10)]
    )

    # Escribir CSV con delimitador | y texto entre comillas
    with open(salida_file, mode='w', newline='', encoding='utf-8') as f_salida:
        escritor = csv.writer(f_salida, delimiter='|', quoting=csv.QUOTE_ALL)
        escritor.writerow(encabezados)

        for fila_idx in range(max_filas):
            claves_fila = []
            sucursales_fila = []
            blocks_fila = []
            caratula_fila = []

            for i in range(1, 10):
                if fila_idx < len(cavidades[i]):
                    entry = cavidades[i][fila_idx]
                    claves_fila.append(entry.get("clave", ""))
                    sucursales_fila.append(entry.get("sucursal", ""))
                    blocks_fila.append(entry.get("bloc", ""))
                    caratula_fila.append(entry.get('portada',""))
                else:
                    claves_fila.append("")
                    sucursales_fila.append("")
                    blocks_fila.append("")
                    caratula_fila.append("")

            fila_completa = claves_fila + sucursales_fila + blocks_fila + caratula_fila
            escritor.writerow(fila_completa)

    print(f"✅ Archivo generado correctamente: {salida_file}")

    f_salida.close()

    # Escribir CSV con delimitador | y texto entre comillas
    with open(salida_clavexsuc, mode='w', newline='', encoding='utf-8') as f2_salida:
        escritor2 = csv.writer(f2_salida)
        encabezados2 = []
        suc1 = ""
        suc2 = ""
        indice_clave = 0
        campos = {}
        k = 0
        for block in blocks:
            suc1 = block.get("Sucursal", "").strip()
            if(suc1!=suc2) and "SUCURSAL" in suc1:
                encabezados2.append(suc1)
                cantidad2 = int(block.get("CantidadTotal","").strip())
                campos[k] = claves[indice_clave : indice_clave + cantidad2]
                indice_clave += cantidad2
                suc2 = suc1
                k += 1
        escritor2.writerow(encabezados2) 

        max_filas = max(len(lista) for lista in campos.values())

        for fila_idx in range(max_filas):
            claves_fila = []

            for i in range(len(encabezados2)):
                if fila_idx < len(campos[i]):
                    entry = campos[i][fila_idx]
                    claves_fila.append(entry)
                else:
                    claves_fila.append("")

            escritor2.writerow(claves_fila)



def main():
    # Archivos de entrada
    archivo1 = "BD_Sucursales_Amarillos.txt"
    archivo2 = "BD_Claves_Amarillos.txt"

    # Leer archivos
    datos1 = leer_archivo_tab(archivo1)
    datos2 = leer_archivo_tab(archivo2)

    calcular_blocks(datos1)
    distribuir_blocks_consecutivos_balanceados()
    claves('BlocksDistribuidos.csv',archivo2,'ClavesDistribuidas.csv', 'ClavesporSucursal.csv')

if __name__ == "__main__":
    main()
