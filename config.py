import os
import json

# ============================================================
#  PROFILE CONFIGURATION
#  Edit these values as defaults before compiling.
#  At runtime the in-app editor saves to profile.json which
#  takes precedence over the values defined here.
# ============================================================

_PROFILE_DEFAULTS = {
    "first_name": "Pedro",
    "last_name": "German Ochoa",
    "title": "Ciencia de Datos / Analisis Funcional / Consultor",
    "phone": "2664317407",
    "email": "pger8a@gmail.com",
    "about": (
        "Profesional con experiencia en diseño de soluciones técnicas, "
        "automatización de procesos e integración de sistemas. "
        "Orientado a la mejora continua con enfoque en eficiencia operacional."
    ),
}


def _profile_json_path():
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "profile.json")


def _load_profile():
    path = _profile_json_path()
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
                merged = dict(_PROFILE_DEFAULTS)
                merged.update(data)
                return merged
        except Exception:
            pass
    return dict(_PROFILE_DEFAULTS)


def save_profile(profile_data):
    """Persist profile changes to profile.json (beside config.py)."""
    path = _profile_json_path()
    with open(path, "w", encoding="utf-8") as f:
        json.dump(profile_data, f, ensure_ascii=False, indent=2)


PROFILE = _load_profile()

# ============================================================
#  ASSETS — rutas relativas a la raíz del proyecto
#  Dejar en None para usar el comportamiento por defecto
# ============================================================

ASSETS = {
    # Logo horizontal (ícono + nombre) — se muestra en sidebar top
    # Recomendado: PNG con fondo transparente o negro, ~300×80 px
    "logo_full":  "assets/icons/logo_full.png",

    # Ícono solo (sin texto) — se muestra como avatar si no hay foto
    # Recomendado: PNG cuadrado, ~128×128 px
    "logo_icon":  "assets/icons/logo_icon.png",

    # Favicon / ícono de ventana
    # Recomendado: PNG o ICO 32×32
    "favicon":    "assets/icons/favicon.ico",

    # Foto de perfil — reemplaza el avatar de iniciales cuando existe
    # Colocar el archivo en assets/profile/ y actualizar la ruta
    # Recomendado: JPG/PNG cuadrado, mínimo 200×200 px
    "profile_photo": "assets/profile/photo.png"
}

# ============================================================
#  FONTS — fuentes personalizadas
#  Colocar los archivos .ttf / .otf en assets/fonts/ y
#  listarlos abajo con el nombre del archivo.
#  La aplicación los cargará automáticamente al iniciar.
#  Si un archivo no existe, se ignora sin errores.
# ============================================================

FONTS = {
    # Formato: "Nombre de la fuente": "nombre_del_archivo.ext"
    "General Sans": "GeneralSans-Regular.otf",
    "Manrope":      "Manrope-Regular.ttf",
    "Mononoki Nerd Font Mono":     "MononokiNerdFontMono-Regular.ttf",

    # Font Awesome 7 Free — descargar desde https://fontawesome.com/download
    "Font Awesome 7 Free Solid":   "Font Awesome 7 Free-Solid-900.otf",
    "Font Awesome 7 Free":         "Font Awesome 7 Free-Regular-400.otf",
    "Font Awesome 7 Brands":       "Font Awesome 7 Brands-Regular-400.otf",
}
