#!/usr/bin/env python3
"""Dessine sur le calendrier de contributions GitHub avec des commits vides horodatés.

GitHub colore chaque jour selon sa part du jour le plus chargé de l'année affichée
(niveau 1 jusqu'à 1/4 du maximum, 2 jusqu'à 1/2, 3 jusqu'à 3/4, 4 au-delà).
Le script vise un niveau par case : le mot au niveau 4, un fond au niveau 1 et un
dégradé symétrique sur les bords. Les contributions réelles (--reel) sont déduites
pour que chaque case tombe dans le niveau voulu.

Aperçu : python3 generer.py --premier-dimanche 2025-11-30 --fin 2026-12-04 --apercu
Flux    : python3 generer.py ... --nom N --email E | git fast-import
"""
import argparse
import datetime as dt
import json

POLICE = {
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "D": ["####.", ".#..#", ".#..#", ".#..#", ".#..#", ".#..#", "####."],
}
COLONNES = 53
FUSEAU = dt.timezone(dt.timedelta(hours=3))


def mot_en_grille(mot, espace=2):
    lignes = [""] * 7
    for i, lettre in enumerate(mot):
        for r in range(7):
            lignes[r] += ("." * espace if i else "") + POLICE[lettre][r]
    return lignes


def niveaux(mot, degrade, espace):
    """Niveau visé (1 à 4) pour chaque case [colonne][ligne]."""
    bords = [int(x) for x in degrade.split(",")] if degrade else []
    grille = [[1] * 7 for _ in range(COLONNES)]
    for i, niv in enumerate(bords):
        for r in range(7):
            grille[i][r] = grille[COLONNES - 1 - i][r] = niv
    lignes = mot_en_grille(mot, espace)
    depart = (COLONNES - len(lignes[0])) // 2
    for r, ligne in enumerate(lignes):
        for c, x in enumerate(ligne):
            if x == "#":
                grille[depart + c][r] = 4
    return grille


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--mot", default="ODOO")
    p.add_argument("--premier-dimanche", required=True, help="1re colonne du calendrier (dimanche)")
    p.add_argument("--fin", required=True, help="dernier jour à remplir (aujourd'hui)")
    p.add_argument("--espace", type=int, default=2, help="colonnes vides entre les lettres")
    p.add_argument("--max", type=int, default=48, help="commits d'un jour du mot (maximum de l'année)")
    p.add_argument("--degrade", default="3,3,3,3,2,2,2,2", help="niveaux du bord vers l'intérieur")
    p.add_argument("--reel", help="JSON {date: contributions hors de ce dépôt}")
    p.add_argument("--nom", default="")
    p.add_argument("--email", default="")
    p.add_argument("--apercu", action="store_true")
    a = p.parse_args()

    debut = dt.date.fromisoformat(a.premier_dimanche)
    fin = dt.date.fromisoformat(a.fin)
    assert debut.weekday() == 6, "la 1re colonne doit commencer un dimanche"
    reel = json.load(open(a.reel)) if a.reel else {}
    # Cible au milieu de chaque tranche, loin des seuils : 1, 3/8, 5/8 du max, puis le max.
    cible = {1: 1, 2: a.max * 3 // 8, 3: a.max * 5 // 8, 4: a.max}

    grille = niveaux(a.mot, a.degrade, a.espace)
    plan = {}
    for c in range(COLONNES):
        for r in range(7):
            jour = debut + dt.timedelta(days=7 * c + r)
            if jour > fin:
                continue
            deja = reel.get(jour.isoformat(), 0)
            assert deja <= a.max, f"{jour} : {deja} contributions réelles dépassent --max"
            plan[jour] = max(0, cible[grille[c][r]] - deja)

    if a.apercu:
        teinte = " ░▒▓█"
        for r in range(7):
            print("".join(teinte[grille[c][r]] if debut + dt.timedelta(7 * c + r) <= fin else " "
                          for c in range(COLONNES)))
        print(f"{sum(plan.values())} commits sur {sum(1 for n in plan.values() if n)} jours")
        return

    out, marque = [], 0
    for jour in sorted(plan):
        for k in range(plan[jour]):
            marque += 1
            ts = int(dt.datetime(jour.year, jour.month, jour.day, 10, k // 60, k % 60, tzinfo=FUSEAU).timestamp())
            msg = f"pixel {jour} ({k + 1}/{plan[jour]})\n"
            ident = f"{a.nom} <{a.email}> {ts} +0300"
            out.append(f"commit refs/heads/main\nmark :{marque}\nauthor {ident}\ncommitter {ident}\n")
            out.append(f"data {len(msg.encode())}\n{msg}")
            if marque > 1:
                out.append(f"from :{marque - 1}\n")
            out.append("\n")
    print("".join(out), end="")


if __name__ == "__main__":
    main()
