import json

with open('db_export.json', encoding='utf-8') as f:
    raw = json.load(f)

# Build lookup dicts
topics_map = {}
for t in raw['project_topics']:
    pid = t['project_id']
    topics_map.setdefault(pid, []).append(t['name'])

skills_map = {}
for s in raw['project_skills']:
    pid = s['project_id']
    skills_map.setdefault(pid, []).append(s['name'])

techs_map = {}
for t in raw['project_technologies']:
    pid = t['project_id']
    techs_map.setdefault(pid, []).append(t['name'])

evidences_map = {}
for e in raw['evidences']:
    pid = e['project_id']
    evidences_map.setdefault(pid, []).append({
        "type": e['type'],
        "title": e['title'],
        "description": e['description']
    })

lessons_map = {}
for l in raw['lessons']:
    pid = l['project_id']
    lessons_map.setdefault(pid, []).append(l['content'])

# Featured list
featured_ids = {7, 13, 15, 18, 19}

projects = []
for p in raw['projects']:
    pid = p['id']
    projects.append({
        "id": pid,
        "title": p['title'],
        "category": p['category'],
        "status": p['status'],
        "featured": pid in featured_ids,
        "period": f"{p['period_start']} – {p['period_end']}",
        "need": p['need'],
        "summary": p['summary'],
        "solution": p['solution'],
        "result": p['result'],
        "observations": p['observations'],
        "topics": topics_map.get(pid, []),
        "skills": skills_map.get(pid, []),
        "technologies": techs_map.get(pid, []),
        "evidences": evidences_map.get(pid, []),
        "lessons": lessons_map.get(pid, [])
    })

data = {
    "profile": {
        "name": "Pedro German Ochoa",
        "title": "Ciencia de Datos / Analisis Funcional / Consultor",
        "email": "pger8a@gmail.com",
        "phone": "2664317407",
        "about": "Profesional con experiencia en diseño de soluciones técnicas, automatización de procesos e integración de sistemas. Orientado a la mejora continua con enfoque en eficiencia operacional."
    },
    "stats": {
        "total": len(projects),
        "featured": len([p for p in projects if p['featured']]),
        "categories": len(raw['categories'])
    },
    "categories": [c['name'] for c in raw['categories']],
    "projects": projects
}

with open('demo/data.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(f"Generated data.json with {len(projects)} projects")
