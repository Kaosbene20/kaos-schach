#!/usr/bin/env python3
"""Lädt alle Chess.com-Partien eines Spielers nach games.json. Nutzung: python3 fetch_games.py NAME"""
import json, sys, urllib.request

UA = {"User-Agent": "PerfectMe-ChessAnalyzer/1.0"}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return json.load(r)


name = sys.argv[1].lower()
games = []
for a in get(f"https://api.chess.com/pub/player/{name}/games/archives")["archives"]:
    games += get(a)["games"]
# Coach-/Daily-Partien liefert die API teils nicht mehr: aus vcache/ (bereits analysiert) wieder aufnehmen,
# damit Achievements und Statistik stabil bleiben.
import glob, os
try:
    import chess, chess.pgn
    have = {g["url"].rstrip("/").rsplit("/", 1)[-1] for g in games}
    for f in glob.glob("vcache/*.json"):
        v = json.load(open(f))
        if v["id"] in have or v.get("time_class") != "daily":
            continue
        game = chess.pgn.Game()
        game.headers["White"], game.headers["Black"] = v["white"]["name"], v["black"]["name"]
        game.headers["ECOUrl"] = "https://www.chess.com/openings/" + v["opening"].replace(" ", "-")
        node = game
        for p in v["plies"][1:]:
            node = node.add_variation(chess.Move.from_uci(p["uci"]))
        games.append({"url": "https://www.chess.com/game/daily/" + v["id"], "rules": "chess", "pgn": str(game),
                      "time_class": v["time_class"], "time_control": v["time_control"], "end_time": v["end"],
                      "white": {"username": v["white"]["name"], "rating": v["white"]["rating"], "result": v["white"]["result"]},
                      "black": {"username": v["black"]["name"], "rating": v["black"]["rating"], "result": v["black"]["result"]}})
except ImportError:
    pass
json.dump(games, open("games.json", "w"))
print(f"{len(games)} Partien gespeichert")
