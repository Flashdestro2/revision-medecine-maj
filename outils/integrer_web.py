#!/usr/bin/env python3
"""Intègre une copie des 4 fichiers JSON dans index.html (secours pour Safari).

Usage : python3 integrer_web.py <index.html> <dossier_contenant_les_json>
Le bloc <script id="embed-data" type="application/json"> est remplacé (ou créé
juste avant le premier <script> de la page). Aucun secret n'est nécessaire.
"""
import json, re, sys, pathlib

html_path = pathlib.Path(sys.argv[1])
data_dir = pathlib.Path(sys.argv[2])
data = {}
for name in ("bank", "fiches", "reco", "local"):
    data[name] = json.loads((data_dir / f"{name}.json").read_text(encoding="utf-8"))
payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
block = f'<script id="embed-data" type="application/json">{payload}</script>'

html = html_path.read_text(encoding="utf-8")
pat = re.compile(r'<script id="embed-data" type="application/json">.*?</script>', re.S)
if pat.search(html):
    html = pat.sub(lambda m: block, html, count=1)
else:
    i = html.index("<script>")
    html = html[:i] + block + "\n" + html[i:]
html_path.write_text(html, encoding="utf-8")
print("intégré :", {k: len(json.dumps(v)) for k, v in data.items()}, "octets")
