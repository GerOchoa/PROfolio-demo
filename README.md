# Knowledge Base Profesional

Base de conocimiento personal para documentar, organizar y gestionar proyectos profesionales.

## Estructura del proyecto

```
professional_kb/
├── main.py                  # Punto de entrada
├── config.py                # ⚙️  Configurar perfil aquí
├── compile.bat              # Compilar con PyInstaller (Windows)
├── KnowledgeBase.spec       # Spec de PyInstaller
├── requirements.txt
├── core/
│   ├── database.py          # Inicialización SQLite
│   └── models.py            # Repositorios de datos
├── ui/
│   ├── styles.py            # Stylesheet global
│   ├── main_window.py       # Ventana principal
│   ├── widgets/
│   │   ├── common.py        # Widgets reutilizables
│   │   └── sidebar.py       # Sidebar con perfil
│   ├── views/
│   │   ├── dashboard.py     # Vista principal
│   │   ├── projects.py      # Lista de proyectos
│   │   ├── stories.py       # Historias (proyectos agrupados en secuencia)
│   │   └── taxonomy.py      # Gestión de taxonomía
│   └── dialogs/
│       ├── project_form.py  # Formulario crear/editar
│       ├── story_form.py    # Formulario de historias
│       └── evidence_dialog.py
└── utils/
    └── helpers.py           # resource_path, utilidades
```

## Configurar perfil

Edita `config.py` **antes de compilar**:

```python
PROFILE = {
    "first_name": "Tu",
    "last_name": "Nombre",
    "title": "Tu Título Profesional",
    "phone": "+54 9 11 0000-0000",
    "email": "tu@email.com",
    "about": "Descripción breve...",
}
```

## Ejecutar en desarrollo

```bash
pip install -r requirements.txt
python main.py
```

## Compilar para distribución

```bash
compile.bat
```

El ejecutable quedará en `dist/KnowledgeBase/KnowledgeBase.exe`.
La base de datos `knowledge_base.db` se crea automáticamente junto al ejecutable.

## Paleta de colores

| Token | Hex |
|---|---|
| Coral principal | `#ED5D5C` |
| Coral hover | `#C94A4A` |
| Teal principal | `#0F7173` |
| Negro | `#0F0F10` |
| Gris oscuro | `#2A2A2E` |

## Roadmap V2

- Generación de CV/Portfolio en PDF
- Exportación a LinkedIn
- Casos de estudio markdown
- Preparación de entrevistas (STAR)
