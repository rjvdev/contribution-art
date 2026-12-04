# contribution-art

Dessine sur le calendrier de contributions GitHub avec des commits vides horodatés (un jour = une case).

GitHub colore chaque jour selon sa part du jour le plus chargé de l'année affichée : niveau 1 jusqu'à 1/4 du maximum,
2 jusqu'à 1/2, 3 jusqu'à 3/4, 4 au-delà. Le script vise un niveau par case : le mot au niveau 4, un fond au niveau 1
et un dégradé symétrique sur les bords. Les contributions réelles passées en `--reel` sont déduites, pour que chaque
case tombe dans le niveau voulu.

```bash
python3 generer.py --premier-dimanche 2025-11-30 --fin 2026-12-04 --reel reel.json --apercu
python3 generer.py --premier-dimanche 2025-11-30 --fin 2026-12-04 --reel reel.json \
  --nom "$(git config user.name)" --email "$(git config user.email)" | git fast-import
```

- `--premier-dimanche` : date de la 1re colonne du calendrier affiché sur le profil.
- `--fin` : dernier jour à remplir (aujourd'hui).
- `--espace` : colonnes vides entre les lettres (par défaut 2).
- `--max` : commits d'un jour du mot ; doit rester le maximum de l'année.
- `--degrade` : niveaux des colonnes, du bord vers l'intérieur (par défaut `3,3,3,3,2,2,2,2`).
- `--reel` : JSON `{"AAAA-MM-JJ": n}` des contributions faites ailleurs.
