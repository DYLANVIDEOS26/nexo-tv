import re
import urllib.request
import urllib.error

ARCHIVO_ENTRADA = "nexo_tv(mdiaz).m3u8"
ARCHIVO_LIMPIO = "canales_activos.m3u8"
ARCHIVO_CAIDOS = "canales_caidos.txt"
TIMEOUT = 6  # segundos por canal


def probar_url(url: str) -> bool:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "VLC/3.0.20 LibVLC/3.0.20"},
    )
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            return 200 <= resp.status < 400
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError):
        return False


def procesar_m3u8(ruta_entrada: str):
    with open(ruta_entrada, "r", encoding="utf-8", errors="ignore") as f:
        lineas = f.readlines()

    salida_limpia = []
    caidos = []
    info_actual = None

    for linea in lineas:
        linea_stripped = linea.strip()

        if linea_stripped.startswith("#EXTINF"):
            # Elimina ocurrencias de "NOMBRE | " (ajusta si el texto exacto varía)
            linea_limpia = re.sub(r"NOMBRE\s*\|\s*", "", linea)
            info_actual = linea_limpia
        elif linea_stripped and not linea_stripped.startswith("#"):
            url = linea_stripped
            es_activo = probar_url(url)

            if es_activo:
                if info_actual:
                    salida_limpia.append(info_actual)
                salida_limpia.append(url + "\n")
            else:
                nombre_canal = info_actual.strip() if info_actual else "Sin nombre"
                caidos.append(f"{nombre_canal} -> {url}")

            info_actual = None
        else:
            if not linea_stripped.startswith("#EXTINF"):
                salida_limpia.append(linea)

    with open(ARCHIVO_LIMPIO, "w", encoding="utf-8") as f:
        f.writelines(salida_limpia)

    with open(ARCHIVO_CAIDOS, "w", encoding="utf-8") as f:
        f.write("\n".join(caidos))

    print(f"Listo. Canales caídos detectados: {len(caidos)}")
    print(f"Lista limpia guardada en: {ARCHIVO_LIMPIO}")
    print(f"Reporte de caídos guardado en: {ARCHIVO_CAIDOS}")


if __name__ == "__main__":
    procesar_m3u8(ARCHIVO_ENTRADA)
