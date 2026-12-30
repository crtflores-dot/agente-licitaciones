import re
import unicodedata

def normalizar(texto):

    texto = unicodedata.normalize("NFD", texto.lower())

    return "".join(
        c for c in texto
        if unicodedata.category(c) != "Mn"
    )

def coincidencias(licitacion, perfil, lista="palabras_clave"):

    texto = normalizar(" ".join(
        [licitacion["nombre"], licitacion["descripcion"]]
        + licitacion["productos"]
    ))

    return [
        palabra for palabra in perfil[lista]
        if re.search(rf"\b{re.escape(palabra)}(s|es)?\b", texto)
    ]

def coincidencias(licitacion, perfil, lista="palabras_clave"):

    texto = normalizar(" ".join(
        [licitacion["nombre"], licitacion["descripcion"]]
        + licitacion["productos"]
    ))

    return [
        palabra for palabra in perfil[lista]
        if re.search(rf"\b{re.escape(palabra)}(s|es)?\b", texto)
    ]

def coincide_rubro(licitacion, perfil):

    prefijos = set(perfil.get("prefijos", []))

    return [
        codigo for codigo in licitacion["codigos"]
        if codigo[:6] in prefijos
    ]


