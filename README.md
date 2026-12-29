# Site Dima Machinery

- `public/` : le site tel qu'il est mis en ligne. Chaque push sur `main` l'envoie sur le cPanel.
- `source/` : ce qui fabrique le site. `machines.json` (catalogue), `textes.py` (présentations), `fiches.json` (données techniques), `config.json` (téléphones, WhatsApp, e-mails).

## Ajouter les fiches techniques
1. Excel rempli : `python3 source/importer_fiches.py fichier.xlsx`
2. PDF du fabricant : le déposer dans `public/fiches/` avec le nom de la page (ex. `homogeneisateur.pdf`). Le bouton de téléchargement apparaît tout seul.
3. `cd source && python3 build.py && npm install && node pack.js`, puis push.

## Secrets GitHub (Settings, Secrets and variables, Actions)
`FTP_HOST`, `FTP_USER`, `FTP_PASSWORD`. `FTP_DIR` est facultatif : sans lui, le site va dans `public_html/` s'il existe, sinon dans le dossier du compte FTP.
Si WordPress est encore dans le dossier, l'envoi est refusé.

## Page d'attente
Tant que `public/bientot.on` existe, les visiteurs voient la page « Notre nouveau site arrive » et le site s'ouvre avec le mot de passe (`public/acces.php`).
Pour ouvrir le site à tous : supprimer `public/bientot.on` et pousser.
