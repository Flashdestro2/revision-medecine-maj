"""Chiffre les JSON de contenu pour l'application Révision Médecine et réécrit manifest.json.
Usage : python3 outils/chiffrer.py <dossier_des_json> <version>
Chiffrement à clé publique (ECDH P-256 + HKDF-SHA256 + AES-256-GCM) : la clé publique ci-jointe
permet seulement de chiffrer ; seule l'application peut déchiffrer. Aucun secret dans ce dépôt."""
import os, sys, json, hashlib
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pub = serialization.load_pem_public_key(open(os.path.join(here, "outils", "cle_publique.pem"), "rb").read())
def chiffrer(data):
    eph = ec.generate_private_key(ec.SECP256R1())
    key = HKDF(hashes.SHA256(), 32, None, b"revmed-v1").derive(eph.exchange(ec.ECDH(), pub))
    epd = eph.public_key().public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
    assert len(epd) == 91
    iv = os.urandom(12)
    return epd + iv + AESGCM(key).encrypt(iv, data, None)
src, ver = sys.argv[1], sys.argv[2]
man_path = os.path.join(here, "manifest.json")
old = json.load(open(man_path)) if os.path.exists(man_path) else {}
if old.get("version") and not ver > old["version"]:
    sys.exit(f"La version {ver} doit être strictement supérieure à {old['version']}")
files = {}
os.makedirs(os.path.join(here, "data"), exist_ok=True)
for n in ["bank.json", "fiches.json", "local.json", "reco.json"]:
    d = open(os.path.join(src, n), "rb").read(); json.loads(d)
    e = chiffrer(d)
    open(os.path.join(here, "data", n + ".enc"), "wb").write(e)
    files[n] = hashlib.sha256(e).hexdigest()
json.dump({"version": ver, "enc": True, "files": files, "app": old.get("app", {"versionCode": 5, "url": "", "note": ""})},
          open(man_path, "w"), ensure_ascii=False, indent=1)
print("OK", ver)
