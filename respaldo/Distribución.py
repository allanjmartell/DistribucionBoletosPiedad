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

def distribuir_blocks_consecutivos_balanceados(archivo_entrada='PrimerBase.csv', archivo_salida='BlocksDistribuidos.csv', cavidades_totales=9):
    with open(archivo_entrada, mode='r', encoding='utf-8') as entrada:
        lector = csv.DictReader(entrada)
        blocks = list(lector)

    # Convertir a enteros las cantidades para sumas
    cantidades = [int(b["CantidadxBlock"]) for b in blocks]
    total_claves = sum(cantidades)
    promedio_por_cavidad = total_claves / cavidades_totales

    cavidades = [[] for _ in range(cavidades_totales)]
    cavidad_actual = 0
    suma_actual = 0

    for i, block in enumerate(blocks):
        cantidad = int(block["CantidadxBlock"])

        if (suma_actual + cantidad > promedio_por_cavidad * 1.15 and cavidad_actual < cavidades_totales - 1):
            # Pasamos a la siguiente cavidad solo si no estamos en la última
            cavidad_actual += 1
            suma_actual = 0

        cavidades[cavidad_actual].append(block)
        suma_actual += cantidad

    # Preparar datos para salida
    encabezado = blocks[0].keys() | {'Cavidad'}
    salida_final = []

    for num, grupo in enumerate(cavidades, start=1):
        for block in grupo:
            cantidad = block["CantidadxBlock"]

            # Insertar carátula
            caratula = {
                "Folio": "",
                "Sucursal": f"SUCURSAL {block['Sucursal']}",
                "FolioIni": "",
                "FolioFin": "",
                "CantidadxBlock": "",
                "CantidadTotal": block["CantidadTotal"],
                "Block": block["Block"],
                "TotalBlocks": block["TotalBlocks"],
                "BanderaBlock": "",
                "Cavidad": num
            }

            block['Cavidad'] = num
            salida_final.append(caratula)
            salida_final.append(block)

    # Escribir archivo final
    with open(archivo_salida, mode='w', newline='', encoding='utf-8') as salida:
        escritor = csv.DictWriter(salida, fieldnames=encabezado)
        escritor.writeheader()
        for fila in salida_final:
            escritor.writerow(fila)

    # Imprimir resumen
    print("\nResumen por cavidad:")
    for i, grupo in enumerate(cavidades, start=1):
        suma = sum(int(b["CantidadxBlock"]) for b in grupo)
        print(f"Cavidad {i}: {len(grupo)} blocks, {suma} claves")

    print(f"\n✅ Archivo generado: {archivo_salida}")

def claves(blocks_file='BlocksDistribuidos.csv', claves_file='BD Claves.txt', salida_file='ClavesDistribuidas.csv'):
    # Leer blocks
    with open(blocks_file, encoding='utf-8') as f_blocks:
        lector_blocks = csv.DictReader(f_blocks)
        blocks = list(lector_blocks)

    # Leer claves con encabezado y tabulador
    with open(claves_file, encoding='utf-8') as f_claves:
        lector_claves = csv.DictReader(f_claves, delimiter='\t')
        claves = [row['Clave'] for row in lector_claves]

    # Preparar cavidades: cada cavidad es una lista de claves o etiquetas
    cavidades = {i: [] for i in range(1, 10)}
    indice_clave = 0
    contador = 1

    for block in blocks:
        cantidad_str = block.get("CantidadxBlock", "").strip()
        cavidad_str = block.get("Cavidad", "").strip()

        # Validación básica
        if cavidad_str == '' or not cavidad_str.isdigit():
            continue
        cavidad = int(cavidad_str)

        # Si es carátula: colocar el número de Block como marcador
        if cantidad_str == '':
            #block_id = block.get("Block", "").strip()
            block_id = "Block " + str(contador)
            cavidades[cavidad].append(block_id)
            continue

        # Validación de cantidad
        if not cantidad_str.isdigit():
            continue
        cantidad = int(cantidad_str)

        # Extraer y asignar claves
        claves_block = claves[indice_clave : indice_clave + cantidad]
        indice_clave += cantidad

        cavidades[cavidad].extend(claves_block)

        contador += 1

    # Determinar cuántas filas se necesitan
    max_filas = max(len(lista) for lista in cavidades.values())
    encabezados = [f"Cavida{i}"for i in range(1, 10)]
    encabezados.extend([f"Sucursal{i}"for i in range(1, 10)])
    encabezados.extend([f"Blocks{i}"for i in range(1, 10)])
    encabezados.extend([f"Claves{i}"for i in range(1, 10)])

    # Escribir CSV final
    with open(salida_file, mode='w', newline='', encoding='utf-8') as f_salida:
        escritor = csv.writer(f_salida, delimiter='|', quoting=csv.QUOTE_ALL)
        escritor.writerow(encabezados)

        for fila_idx in range(max_filas):
            fila = []
            for c in range(1, 10):
                claves_cavidad = cavidades[c]
                if fila_idx < len(claves_cavidad):
                    fila.append(claves_cavidad[fila_idx])
                else:
                    fila.append('')
            escritor.writerow(fila)

    print(f"✅ Archivo generado correctamente: {salida_file}")

def main():
    # Archivos de entrada
    archivo1 = "BD Sucursales.txt"
    archivo2 = "BD Claves.txt"

    # Leer archivos
    datos1 = leer_archivo_tab(archivo1)
    datos2 = leer_archivo_tab(archivo2)

    calcular_blocks(datos1)
    distribuir_blocks_consecutivos_balanceados()
    claves()

    # Mostrar resultados (solo las primeras filas como ejemplo)
    print("Contenido de archivo1.txt:")
    for fila in datos1[:5]:
        print(fila)

    print("\nContenido de archivo2.txt:")
    for fila in datos2[:5]:
        print(fila)

if __name__ == "__main__":
    main()
