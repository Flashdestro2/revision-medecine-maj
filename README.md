# Révision Médecine — contenu chiffré

Ce dépôt sert aux mises à jour automatiques de l'application Android **Révision Médecine**.
Le contenu (`data/*.enc`) est chiffré (AES-256-GCM) : seule l'application peut le lire.

- `manifest.json` : version du contenu et empreinte SHA-256 de chaque fichier chiffré ; l'application refuse tout fichier dont l'empreinte ne correspond pas.
- `outils/chiffrer.py` : script utilisé par la veille mensuelle pour chiffrer et publier une nouvelle version (clé publique seulement : elle permet de chiffrer, pas de lire).

Ne pas modifier les fichiers à la main.
