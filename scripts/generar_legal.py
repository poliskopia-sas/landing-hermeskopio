#!/usr/bin/env python3
"""Genera las páginas legales de site/ a partir de legal/*.md.

legal/<documento>-v<N>.md es la fuente. Por cada documento publicado
(privacidad, términos y autorización) escribe:

  site/<documento>/v<N>/index.html   una página por versión, que nunca cambia
  site/<documento>/index.html        la versión más alta, que es la vigente

Una versión publicada no se edita: un cambio es un archivo -v<N+1>.md nuevo.

Uso:
  python3 scripts/generar_legal.py                      # escribe en site/
  python3 scripts/generar_legal.py --vista-previa DIR   # escribe en DIR, aunque falten datos
  python3 scripts/generar_legal.py --comprobar          # falla si site/ no coincide con legal/

Mientras un texto tenga espacios [[...]] sin llenar (los datos de la SAS, los
plazos de A.10...), no se escribe en site/: se publicaría un documento
incompleto. --comprobar los da por pendientes y no falla.

Solo usa la biblioteca estándar: el sitio no tiene build ni dependencias, y
el Markdown de legal/ usa un subconjunto pequeño (títulos, párrafos, listas,
tablas, negrilla, código y enlaces).
"""

from __future__ import annotations

import argparse
import html
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
LEGAL = RAIZ / "legal"
SITE = RAIZ / "site"
PUBLICADOS = ("privacidad", "terminos", "autorizacion")
PENDIENTE = re.compile(r"\[\[[^\]]*\]\]")


def leer(ruta: Path) -> tuple[dict[str, str], str]:
    texto = ruta.read_text(encoding="utf-8")
    meta: dict[str, str] = {}
    if texto.startswith("---\n"):
        cabecera, _, texto = texto[4:].partition("\n---\n")
        for linea in cabecera.splitlines():
            clave, _, valor = linea.partition(":")
            meta[clave.strip()] = valor.strip().strip('"')
    return meta, texto


def en_linea(texto: str) -> str:
    """Negrilla, código y enlaces dentro de una línea, con el resto escapado."""
    partes = re.split(r"(`[^`]+`)", texto)
    salida = []
    for parte in partes:
        if parte.startswith("`") and parte.endswith("`") and len(parte) > 1:
            salida.append(f"<code>{html.escape(parte[1:-1])}</code>")
            continue
        t = html.escape(parte, quote=False)
        t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
        t = re.sub(
            r"\[([^\]]+)\]\(([^)\s]+)\)",
            lambda m: f'<a href="{html.escape(m.group(2))}">{m.group(1)}</a>',
            t,
        )
        salida.append(t)
    return "".join(salida)


def a_html(markdown: str) -> str:
    lineas = markdown.strip("\n").splitlines()
    salida: list[str] = []
    i = 0
    while i < len(lineas):
        linea = lineas[i]
        if not linea.strip():
            i += 1
        elif linea.startswith("#"):
            nivel = len(linea) - len(linea.lstrip("#"))
            salida.append(f"<h{nivel}>{en_linea(linea[nivel:].strip())}</h{nivel}>")
            i += 1
        elif linea.strip() == "---":
            salida.append("<hr />")
            i += 1
        elif linea.startswith("|"):
            filas = []
            while i < len(lineas) and lineas[i].startswith("|"):
                filas.append([c.strip() for c in lineas[i].strip().strip("|").split("|")])
                i += 1
            cabecera, cuerpo = filas[0], [f for f in filas[2:]]
            salida.append("<table>")
            salida.append(
                "<thead><tr>" + "".join(f"<th>{en_linea(c)}</th>" for c in cabecera) + "</tr></thead>"
            )
            salida.append("<tbody>")
            for fila in cuerpo:
                salida.append("<tr>" + "".join(f"<td>{en_linea(c)}</td>" for c in fila) + "</tr>")
            salida.append("</tbody></table>")
        elif re.match(r"^(\s*)([-*]|\d+\.) ", linea):
            salida.extend(lista(lineas, i))
            while i < len(lineas) and (
                re.match(r"^(\s*)([-*]|\d+\.) ", lineas[i]) or lineas[i].startswith("  ")
            ):
                i += 1
        else:
            parrafo = []
            while i < len(lineas) and lineas[i].strip() and not re.match(
                r"^(#|\||---$|\s*([-*]|\d+\.) )", lineas[i]
            ):
                parrafo.append(lineas[i].strip())
                i += 1
            salida.append(f"<p>{en_linea(' '.join(parrafo))}</p>")
    return "\n".join(salida)


def lista(lineas: list[str], i: int, sangria: int = 0) -> list[str]:
    """Una lista (con listas anidadas por sangría) que empieza en lineas[i]."""
    ordenada = bool(re.match(r"^\s*\d+\. ", lineas[i]))
    etiqueta = "ol" if ordenada else "ul"
    salida = [f"<{etiqueta}>"]
    while i < len(lineas):
        m = re.match(r"^(\s*)([-*]|\d+\.) (.*)$", lineas[i])
        if not m or len(m.group(1)) < sangria:
            break
        if len(m.group(1)) > sangria:
            sub = lista(lineas, i, len(m.group(1)))
            salida[-1] = salida[-1].removesuffix("</li>") + "".join(sub) + "</li>"
            while i < len(lineas):
                m2 = re.match(r"^(\s*)([-*]|\d+\.) ", lineas[i])
                if not m2 or len(m2.group(1)) <= sangria:
                    break
                i += 1
            continue
        salida.append(f"<li>{en_linea(m.group(3))}</li>")
        i += 1
    salida.append(f"</{etiqueta}>")
    return salida


PLANTILLA = """<!doctype html>
<html lang="es">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <meta
      http-equiv="Content-Security-Policy"
      content="default-src 'none'; style-src 'self'; img-src 'self'; base-uri 'none'; form-action 'none'"
    />
    <meta name="referrer" content="no-referrer" />
    <title>{titulo} — Hermeskopio</title>
    <meta name="description" content="{descripcion}" />
    <meta name="theme-color" content="#6366f1" />
    <link rel="icon" type="image/png" href="/assets/icono.png" />
    <link rel="apple-touch-icon" href="/assets/apple-touch-icon.png" />
    <link rel="canonical" href="https://hermeskopio.com{ruta}" />
    <meta property="og:type" content="website" />
    <meta property="og:site_name" content="Hermeskopio" />
    <meta property="og:locale" content="es_CO" />
    <meta property="og:url" content="https://hermeskopio.com{ruta}" />
    <meta property="og:title" content="{titulo} — Hermeskopio" />
    <meta property="og:description" content="{descripcion}" />
    <meta property="og:image" content="https://hermeskopio.com/assets/og.png" />
    <meta property="og:image:width" content="1200" />
    <meta property="og:image:height" content="630" />
    <meta property="og:image:alt" content="Logo de Hermeskopio" />
    <meta name="twitter:card" content="summary_large_image" />
    <link rel="stylesheet" href="/assets/styles.css" />
  </head>
  <body>
    <header class="site-header">
      <div class="wrap">
        <a class="brand" href="/">
          <img src="/assets/icono.png" alt="" width="36" height="36" />
          Hermeskopio
        </a>
        <nav class="site-nav" aria-label="Principal">
          <a href="/">Inicio</a>
          <a href="/#contacto">Contacto</a>
        </nav>
      </div>
    </header>

    <!-- Generado por scripts/generar_legal.py a partir de {fuente}. No editar a mano. -->
    <main class="doc">
      <div class="wrap narrow">
{cuerpo}
      </div>
    </main>

    <footer class="site-footer">
      <div class="wrap">
        <p>© 2026 Hermeskopio</p>
        <ul>
          <li><a href="/privacidad/">Política de privacidad</a></li>
          <li><a href="/terminos/">Términos y condiciones</a></li>
          <li><a href="/eliminar-cuenta/">Eliminar mi cuenta</a></li>
          <li><a href="/seguridad/">Reportar una vulnerabilidad</a></li>
        </ul>
      </div>
    </footer>
  </body>
</html>
"""


def pagina(fuente: Path, ruta: str) -> str:
    meta, texto = leer(fuente)
    cuerpo = "\n".join("        " + l if l else l for l in a_html(texto).splitlines())
    return PLANTILLA.format(
        titulo=html.escape(meta.get("titulo", "")),
        descripcion=html.escape(meta.get("descripcion", "")),
        ruta=ruta,
        fuente=f"legal/{fuente.name}",
        cuerpo=cuerpo,
    )


def versiones(documento: str) -> list[tuple[int, Path]]:
    encontradas = []
    for ruta in LEGAL.glob(f"{documento}-v*.md"):
        m = re.fullmatch(rf"{documento}-v(\d+)\.md", ruta.name)
        if m:
            encontradas.append((int(m.group(1)), ruta))
    return sorted(encontradas)


def paginas() -> tuple[dict[Path, str], list[str]]:
    """Las páginas a escribir (ruta relativa → HTML) y los textos con pendientes."""
    salida: dict[Path, str] = {}
    pendientes: list[str] = []
    for documento in PUBLICADOS:
        lista_versiones = versiones(documento)
        if not lista_versiones:
            continue
        for numero, fuente in lista_versiones:
            faltan = sorted(set(PENDIENTE.findall(fuente.read_text(encoding="utf-8"))))
            if faltan:
                pendientes.append(f"legal/{fuente.name}: {', '.join(faltan)}")
            salida[Path(documento, f"v{numero}", "index.html")] = pagina(
                fuente, f"/{documento}/v{numero}/"
            )
        _, vigente = lista_versiones[-1]
        salida[Path(documento, "index.html")] = pagina(vigente, f"/{documento}/")
    return salida, pendientes


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    grupo = parser.add_mutually_exclusive_group()
    grupo.add_argument("--vista-previa", type=Path, metavar="DIR")
    grupo.add_argument("--comprobar", action="store_true")
    args = parser.parse_args()

    salida, pendientes = paginas()

    if args.vista_previa:
        for ruta, contenido in salida.items():
            destino = args.vista_previa / ruta
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(contenido, encoding="utf-8")
        print(f"Vista previa en {args.vista_previa} ({len(salida)} páginas).")
        for p in pendientes:
            print(f"  Pendiente: {p}")
        return 0

    if pendientes:
        print("Los textos legales tienen espacios sin llenar; no se publican todavía:")
        for p in pendientes:
            print(f"  {p}")
        return 0 if args.comprobar else 1

    distintas = [r for r, c in salida.items() if not (SITE / r).exists()
                 or (SITE / r).read_text(encoding="utf-8") != c]
    if args.comprobar:
        if distintas:
            print("site/ no coincide con legal/. Corre scripts/generar_legal.py:")
            for r in distintas:
                print(f"  site/{r}")
            return 1
        print("site/ coincide con legal/.")
        return 0

    for ruta in distintas:
        destino = SITE / ruta
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(salida[ruta], encoding="utf-8")
        print(f"Escrito site/{ruta}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
