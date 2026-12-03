import time
import requests

# ========= CONFIG =========

TOTALCORNER_TOKEN = "3ba194aed56cca11"
TELEGRAM_BOT_TOKEN = "8556542608:AAFJPKo0CBuFfwVfRqdkiEUrX2Rh5mNNmxQ"
TELEGRAM_CHAT_ID = 724772537

POLL_INTERVAL_SECONDS = 10

TC_URL_TODAY = "https://api.totalcorner.com/v1/match/today"
TG_URL_SEND = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"


def send_msg(text: str):
    """Invia un messaggio al bot Telegram."""
    try:
        requests.post(
            TG_URL_SEND,
            data={"chat_id": TELEGRAM_CHAT_ID, "text": text},
            timeout=10
        )
    except:
        pass

def parse_pair(lst):
    """Converte [home, away] in due interi (home, away)."""
    if isinstance(lst, list) and len(lst) >= 2:
        try:
            return int(lst[0]), int(lst[1])
        except:
            return 0, 0
    return 0, 0


def parse_handicap(match):
   """
   Legge SOLO l'handicap LIVE (i_asian).

   - Se i_asian esiste e si può convertire -> lo usa.
   - Se i_asian manca o è sporco -> restituisce (None, None).

   NON usa più p_asian (handicap di apertura).
   """

   live = match.get("i_asian")
   if not live:
       return None, None

   # può essere stringa o lista
   if isinstance(live, list):
       raw = str(live[0]).split(",")[0].strip()
   else:
       raw = str(live).split(",")[0].strip()

   if not raw:
       return None, None

   try:
       val = float(raw.replace("+", ""))
       return val, raw
   except Exception:
       return None, None


def is_female_match(sex_value, home, away):
   """Restituisce True solo se la partita è femminile (basato SOLO sui 5 termini richiesti)."""

   # Prendiamo tutto in forma minuscola per confronti sicuri
   s = str(sex_value).lower()
   hn = str(home).lower()
   an = str(away).lower()

   # I 5 termini indicati, convertiti in minuscolo per confronto
   keywords = [
       "femminile",  # femminile
       "women",      # Women
       "damen"       # Damen
   ]

   # 1) Controllo nel campo 'sex'
   for kw in keywords:
       if s == kw or kw in s:
           return True

   # 2) Controllo nei nomi delle squadre
   text = (hn + " " + an).lower()
   # controllo specifico
   if "(w)" in text or "(f)" in text:
       return True
   for kw in keywords:
       if kw in text:
           return True

   return False


def get_live():
    """Legge le partite live di oggi da match/today."""
    params = {
        "token": TOTALCORNER_TOKEN,
        "type": "inplay",
        # colonne: gol, stato, nomi, sesso, attacchi, pericolosi, tiri, handicap
        "columns": "hg,ag,status,h,a,l,start,sex,attacks,dangerousAttacks,dang_attacks_h,shotOn,shotOff,asian,xg,goalLine",
    }
    try:
        r = requests.get(TC_URL_TODAY, params=params, timeout=15)
    except Exception:
        return []

    if r.status_code != 200:
        return []

    try:
        js = r.json()
    except Exception:
        return []

    if not js.get("success"):
        return []

    data = js.get("data", [])
    if not isinstance(data, list):
        return []

    return data


def main():
    print("SCRIPT PRINCIPALE: REGOLA 1 + REGOLA 2 (indipendenti, niente finali)\n")

    # match_id -> {"r1": bool, "r2": bool}
    tracked = {}
    ht_shots_on = {}
    ht_dangerous_attacks = {}

    while True:
        matches = get_live()
        print("\n==============================")
        print(f"Trovate {len(matches)} partite. Controllo...")

        for m in matches:
            try:
                match_id = m.get("id")
                if not match_id:
                    continue

                if match_id not in tracked:
                    tracked[match_id] = {"r1": False, "r2": False, "r3": False, "r4": False, "r5": False, "r6": False, "r7": False, "r8": False, "r9": False, "r10": False, "r11": False, "r12": False, "r13": False, "r14": False, "r15": False, "r16": False, "r17": False, "r18": False, "r19": False, "r20": False, "r21": False, "r22": False, "r23": False, "r24": False, "r25": False, "r26": False, "r27": False, "r28": False, "r29": False, "r30": False, "r31": False, "r32": False, "r33": False, "r34": False, "r5_result_changed": False, "r3_result_changed": False, "r9_result_changed": False, "r11_result_changed": False, "r13_result_changed": False, "r2_result_changed": False, "r15_result_changed": False, "r4_result_changed": False, "r6_result_changed": False, "r17_result_changed": False, "r25_result_changed": False, "r26_result_changed": False, "r28_result_changed": False, "r29_result_changed": False, "r33_result_changed": False, "r1_result_changed": False, "r22_result_changed": False}
                state = tracked[match_id]

                league = m.get("l", "?")
                league_str = str(league).lower()
                home = m.get("h", "?")
                away = m.get("a", "?")
                start = m.get("start", "?")
                sex = m.get("sex", "")
                hid = m.get("hid")
                aid = m.get("aid")
                handi_val, handi_raw = parse_handicap(m)

                # NO ESoccer / e-football
                if ("esoccer" in league_str or
                    "e-football" in league_str or
                    "efootball" in league_str or
                    "e-soccer" in league_str or
                    "friendlies" in league_str or
                    "international" in league_str or
                    "usa" in league_str or
                    "80 mins play" in league_str or
                    "paraguay" in league_str or
                    "uruguay" in league_str or
                    "friend" in league_str or
                    "friendly" in league_str or
                    "Beach" in league_str or
                    "argentina" in league_str):
                    continue

                # MINUTO
                try:
                    minute = int(str(m.get("status")))
                except Exception:
                    continue

                # GOL (solo per info)
                try:
                    hg = int(str(m.get("hg", "0")))
                    ag = int(str(m.get("ag", "0")))
                except Exception:
                    hg, ag = 0, 0

                # ATTACCHI TOTALI
                att_h, att_a = parse_pair(m.get("attacks") or [])

                # ATTACCHI PERICOLOSI
                datt_h, datt_a = parse_pair(
                    m.get("dangerousAttacks")
                    or m.get("dang_attacks")
                    or m.get("dangerous_attacks")
                    or []
                )

                # TIRI IN PORTA
                on_h, on_a = parse_pair(
                    m.get("shotOn")
                    or m.get("shot_on")
                    or []
                )

                # TIRI FUORI
                off_h, off_a = parse_pair(
                    m.get("shotOff")
                    or m.get("shot_off")
                    or []
                )

                tot_shots_h = on_h + off_h
                tot_shots_a = on_a + off_a

                handi_val, handi_raw = parse_handicap(m)

                # XG CASA E OSPITE
                xg_data = m.get("xg")
                if isinstance(xg_data, list) and len(xg_data) >= 2:
                    xg_h = xg_data[0]
                    xg_a = xg_data[1]
                else:
                    xg_h = "N/D"
                    xg_a = "N/D"

                # GOL LINE PRE-MATCH
                p_goal = m.get("p_goal")
                p_asian = m.get("p_asian")

                # RISULTATO PRIMO TEMPO
                hf_hg = m.get("hf_hg")
                hf_ag = m.get("hf_ag")

                # TIRI IN PORTA E FUORI PRIMO TEMPO
                shot_on_ht = m.get("shot_on_h") or []
                shot_off_ht = m.get("shot_off_h") or []

                # ATTACCHI PERICOLOSI PRIMO TEMPO
                dangerous_attacks_ht = m.get("dang_attacks_h") or []

                # CONFIGURAZIONE GOL LINE PRE-MATCH
                gol_line_1 = 2.5
                gol_line_2 = 3.0

                # CONFIGURAZIONE CARTELLINI ROSSI
                red_h = int(m.get("hrc") or 0)
                red_a = int(m.get("arc") or 0)
                
                # CONFIGURAZIONE STATO PRIMO/SECONDO TEMPO
                ish = m.get("ish")

                # DEBUG NEL TERMINALE
                print(
                    f"  {league} | {home} vs {away} | {minute}' | {hg}-{ag} "
                    f"(att={att_h}-{att_a}, dang={datt_h}-{datt_a}, "
                    f"ON={on_h}-{on_a}, OFF={off_h}-{off_a}, HANDI={handi_raw}, xG={xg_h}-{xg_a}, P_GOAL={p_goal}, P_ASIAN={p_asian}, PRIMO TEMPO={hf_hg}-{hf_ag}, ROSSI={red_h}-{red_a}, ISH={ish}, TIRI IN PORTA PT={shot_on_ht}, TIRI FUORI PT={shot_off_ht}, DANGEROUS ATTACKS PT={dangerous_attacks_ht}"
                )

                # MEMORIZZAZIONE TIRI IN PORTA/FUORI E ATTACCHI PERICOLOSI PRIMO TEMPO
                if ish == "1" and match_id not in ht_shots_on:
                    if (isinstance(shot_on_ht, list) and len(shot_on_ht) >= 2
                        and isinstance(shot_off_ht, list) and len(shot_off_ht) >= 2):
                        try:
                            on_ht_h = int(shot_on_ht[0])
                            on_ht_a = int(shot_on_ht[1])

                            off_ht_h = int(shot_off_ht[0])
                            off_ht_a = int(shot_off_ht[1])
                            hf_ht_h = int(hf_hg)
                            hf_ht_a = int(hf_ag)

                            dang_ht_h = None
                            dang_ht_a = None

                            if isinstance(dangerous_attacks_ht, list) and len(dangerous_attacks_ht) >= 2:
                                dang_ht_h = int(dangerous_attacks_ht[0])
                                dang_ht_a = int(dangerous_attacks_ht[1])

                            ht_shots_on[match_id] = {
                                "lega": league,
                                "casa": home,
                                "ospite": away,
                                "tiri_porta_casa": on_ht_h,
                                "tiri_porta_ospite": on_ht_a,
                                "tiri_fuori_casa": off_ht_h,
                                "tiri_fuori_ospite": off_ht_a,
                                "tiri_totali_casa": on_ht_h + off_ht_h,
                                "tiri_totali_ospite": on_ht_a + off_ht_a,
                                "risultato_pt_casa": hf_ht_h,
                                "risultato_pt_ospite": hf_ht_a,
                                "attacchi_pericolosi_casa": dang_ht_h,
                                "attacchi_pericolosi_ospite": dang_ht_a
                            }

                            print(
                                f"  [MEMORIZZATA FINE PT] {home} vs {away} | "
                                f"Tiri in porta PT: {on_ht_h}-{on_ht_a} | "
                                f"Tiri fuori PT: {off_ht_h}-{off_ht_a} | "
                                f"Tiri totali PT: {on_ht_h + off_ht_h}-{on_ht_a + off_ht_a} | "
                                f"Attacchi pericolosi PT: {dang_ht_h}-{dang_ht_a}"
                            )

                        except (ValueError, TypeError):
                            pass

                # ================= ⚽ GIOCA FAVORITA OSPITE PAREGGIA AL 75° =================
                # (come l’abbiamo testata prima, solo la favorita casa con handi -6..-1.0)
                # CONTROLLO RISULTATO SOLO REGOLA 5
                if match_id in ht_shots_on and not state["r1_result_changed"]:
                    if (
                        hg != ht_shots_on[match_id]["risultato_pt_casa"]
                        or ag != ht_shots_on[match_id]["risultato_pt_ospite"]
                    ):
                        state["r1_result_changed"] = True

                # CALCOLO ATTACCHI PERICOLOSI SECONDO TEMPO
                attacchi_pericolosi_casa_2t = 0
                attacchi_pericolosi_ospite_2t = 0

                if match_id in ht_shots_on:
                    base_dang_h = ht_shots_on[match_id]["attacchi_pericolosi_casa"]
                    base_dang_a = ht_shots_on[match_id]["attacchi_pericolosi_ospite"]

                    if base_dang_h is not None:
                        attacchi_pericolosi_casa_2t = datt_h - base_dang_h

                    if base_dang_a is not None:
                        attacchi_pericolosi_ospite_2t = datt_a - base_dang_a
                if (
                    not state["r1"]                 # non ancora mandato
                    and not state["r1_result_changed"]  # risultato non cambiato
                    and not is_female_match(sex, home, away)   # solo maschi
                    and handi_val is not None
                    and red_h == 0
                    and red_a == 0
                    and +0.5 <= handi_val <= +4.0
                    and ish == "1"
                    and minute in [52]
                    and f"{hf_hg}-{hf_ag}" in (
                        "0-0",
                        "1-1"
                    )
                    and attacchi_pericolosi_casa_2t >= 0                            # Attacchi pericolosi casa 2°T    
                    and attacchi_pericolosi_ospite_2t >= 5                         # Attacchi pericolosi ospite 2°T          
                    and on_h >= ht_shots_on[match_id]["tiri_porta_casa"] + 0        # Tiri in porta casa 2°T
                    and on_a >= ht_shots_on[match_id]["tiri_porta_ospite"] + 1      # Tiri in porta ospite 2°T
                    and off_h >= ht_shots_on[match_id]["tiri_fuori_casa"] + 0       # Tiri fuori casa 2°T
                    and off_a >= ht_shots_on[match_id]["tiri_fuori_ospite"] + 0     # Tiri fuori ospite 2°T
                    and (on_h - ht_shots_on[match_id]["tiri_porta_casa"]) + (off_h - ht_shots_on[match_id]["tiri_fuori_casa"]) >= 0      # Tiri totali casa 2°T
                    and (on_a - ht_shots_on[match_id]["tiri_porta_ospite"]) + (off_a - ht_shots_on[match_id]["tiri_fuori_ospite"]) >= 2  # Tiri totali ospite 2°T
                    and ht_shots_on[match_id]["attacchi_pericolosi_casa"] >= 0      # Attacchi pericolosi casa 1°T
                    and ht_shots_on[match_id]["attacchi_pericolosi_ospite"] >= 35   # Attacchi pericolosi ospite 1°T
                    and ht_shots_on[match_id]["tiri_porta_casa"] >= 0               # Tiri in porta casa 1°T
                    and ht_shots_on[match_id]["tiri_porta_ospite"] >= 4             # Tiri in porta ospite 1°T
                    and ht_shots_on[match_id]["tiri_totali_casa"] >= 0              # Tiri totali casa 1°T
                    and ht_shots_on[match_id]["tiri_totali_ospite"] >= 8            # Tiri totali ospite 1°T
                    and datt_a >= 0                 # attacchi pericolosi ospite
                    and on_a >= 0                    # tiri in porta ospite
                    and off_a >= 0                   # tiri fuori ospite
                    and tot_shots_a >= 0             # tiri totali ospite
                    and isinstance(p_goal, list)
                    and len(p_goal) == 1
                    and max(float(x.strip()) for x in p_goal[0].split(",")) >= 3.5
                    and isinstance(p_asian, list)
                    and len(p_asian) == 1
                    and max(float(x.strip()) for x in p_asian[0].split(",")) >= +2.0
                ):
                    over_line = hg + ag + 0.5
                    msg = (
                        "GIOCA FAVORITA OSPITE AL 75°\n\n"
                        f"✅ OVER {over_line:.1f} al Minuto 75\n"
                        "🔴 GIOCARE 5 💶\n\n"
                        f"Lega: {league}\n"
                        f"Partita: {home} vs {away}\n"
                        f"Ora inizio: {start}\n\n"
                        f"Minuto: {minute}' Secondo Tempo\n"
                        f"Handicap live: {handi_raw}\n\n"
                        f"Handicap iniziale: {p_asian}\n"
                        f"Gol line: {p_goal}\n"
                        f"Attacchi peric. live: {datt_h} - {datt_a}\n"
                        f"Attacchi pericolosi 2°T: {attacchi_pericolosi_casa_2t}-{attacchi_pericolosi_ospite_2t}\n"
                        f"Tiri in porta 2°T: {tiri_porta_2t}-{tiri_porta_2t_ospite}\n"
                        f"Tiri fuori 2°T: {tiri_fuori_2t}-{tiri_fuori_2t_ospite}\n"
                        f"Tiri totali 2°T: {(on_h - ht_shots_on[match_id]['tiri_porta_casa']) + (off_h - ht_shots_on[match_id]['tiri_fuori_casa'])}-{(on_a - ht_shots_on[match_id]['tiri_porta_ospite']) + (off_a - ht_shots_on[match_id]['tiri_fuori_ospite'])}\n"
                        f"Attacchi pericolosi 1°T: {ht_shots_on[match_id]['attacchi_pericolosi_casa']}-{ht_shots_on[match_id]['attacchi_pericolosi_ospite']}\n"
                        f"Tiri in porta 1°T: {ht_shots_on[match_id]['tiri_porta_casa']}-{ht_shots_on[match_id]['tiri_porta_ospite']}\n"
                        f"Tiri fuori 1°T: {ht_shots_on[match_id]['tiri_fuori_casa']}-{ht_shots_on[match_id]['tiri_fuori_ospite']}\n"
                        f"Tiri in porta live: {on_h} - {on_a}\n"
                        f"Tiri fuori live: {off_h} - {off_a}\n"
                        f"Risultato 1°T: {hf_hg}-{hf_ag}\n"
                        f"Risultato live: {hg} - {ag}\n\n"
                        f"✅ OVER {over_line:.1f} al minuto 75\n"
                        "🔴 GIOCARE 5 💶\n\n"
                        "------------------------\n"
                        "🔵 QUOTA MINIMA → 1.40\n"
                    )
                    send_msg(msg)
                    state["r1"] = True

                # ================= ⚽ GIOCA FAVORITA OSPITE PAREGGIA =================
                # CONTROLLO RISULTATO SOLO REGOLA 5
                if match_id in ht_shots_on and not state["r2_result_changed"]:
                    if (
                        hg != ht_shots_on[match_id]["risultato_pt_casa"]
                        or ag != ht_shots_on[match_id]["risultato_pt_ospite"]
                    ):
                        state["r2_result_changed"] = True

                # CALCOLO ATTACCHI PERICOLOSI SECONDO TEMPO
                attacchi_pericolosi_casa_2t = 0
                attacchi_pericolosi_ospite_2t = 0

                if match_id in ht_shots_on:
                    base_dang_h = ht_shots_on[match_id]["attacchi_pericolosi_casa"]
                    base_dang_a = ht_shots_on[match_id]["attacchi_pericolosi_ospite"]

                    if base_dang_h is not None:
                        attacchi_pericolosi_casa_2t = datt_h - base_dang_h

                    if base_dang_a is not None:
                        attacchi_pericolosi_ospite_2t = datt_a - base_dang_a
                if (
                    not state["r2"]                 # non ancora mandato
                    and not state["r2_result_changed"]  # risultato non cambiato
                    and not is_female_match(sex, home, away)   # solo maschi
                    and handi_val is not None
                    and red_h == 0
                    and red_a == 0
                    and +0.0 <= handi_val <= +4.0
                    and ish == "1"
                    and 55 <= minute <= 60
                    and f"{hf_hg}-{hf_ag}" in (
                        "0-0",
                        "1-1"
                    )
                    and match_id in ht_shots_on
                    and attacchi_pericolosi_casa_2t >= 0                            # Attacchi pericolosi casa 2°T    
                    and attacchi_pericolosi_ospite_2t >= 14                         # Attacchi pericolosi ospite 2°T          
                    and on_h >= ht_shots_on[match_id]["tiri_porta_casa"] + 0        # Tiri in porta casa 2°T
                    and on_a >= ht_shots_on[match_id]["tiri_porta_ospite"] + 3      # Tiri in porta ospite 2°T
                    and off_h >= ht_shots_on[match_id]["tiri_fuori_casa"] + 0       # Tiri fuori casa 2°T
                    and off_a >= ht_shots_on[match_id]["tiri_fuori_ospite"] + 0     # Tiri fuori ospite 2°T
                    and (on_h - ht_shots_on[match_id]["tiri_porta_casa"]) + (off_h - ht_shots_on[match_id]["tiri_fuori_casa"]) >= 0      # Tiri totali casa 2°T
                    and (on_a - ht_shots_on[match_id]["tiri_porta_ospite"]) + (off_a - ht_shots_on[match_id]["tiri_fuori_ospite"]) >= 3  # Tiri totali ospite 2°T
                    and ht_shots_on[match_id]["attacchi_pericolosi_casa"] >= 0      # Attacchi pericolosi casa 1°T
                    and ht_shots_on[match_id]["attacchi_pericolosi_ospite"] >= 35   # Attacchi pericolosi ospite 1°T
                    and ht_shots_on[match_id]["tiri_porta_casa"] >= 0               # Tiri in porta casa 1°T
                    and ht_shots_on[match_id]["tiri_porta_ospite"] >= 3             # Tiri in porta ospite 1°T
                    and off_h >= 0                   # tiri fuori casa
                    and tot_shots_h >= 0             # tiri totali casa
                    and isinstance(p_goal, list)
                    and len(p_goal) == 1
                    and max(float(x.strip()) for x in p_goal[0].split(",")) >= 3.5
                    and isinstance(p_asian, list)
                    and len(p_asian) == 1
                    and max(float(x.strip()) for x in p_asian[0].split(",")) >= +2.0
                ):
                    tiri_porta_2t = on_h - ht_shots_on[match_id]["tiri_porta_casa"]
                    tiri_porta_2t_ospite = on_a - ht_shots_on[match_id]["tiri_porta_ospite"]
                    tiri_fuori_2t = off_h - ht_shots_on[match_id]["tiri_fuori_casa"]
                    tiri_fuori_2t_ospite = off_a - ht_shots_on[match_id]["tiri_fuori_ospite"]
                    over_line = hg + ag + 0.5
                    msg = (
                        "⚽ GIOCA FAVORITA OSPITE PAREGGIA\n\n"
                        f"✅ OVER {over_line:.1f} al Minuto 85\n"
                        "🔴 GIOCARE 10 💶\n\n"
                        f"Lega: {league}\n"
                        f"Partita: {home} vs {away}\n"
                        f"Ora inizio: {start}\n\n"
                        f"Minuto: {minute}' Secondo Tempo\n"
                        f"Handicap live: {handi_raw}\n\n"
                        f"Handicap iniziale: {p_asian}\n"
                        f"Gol line: {p_goal}\n"
                        f"Attacchi peric. live: {datt_h} - {datt_a}\n"
                        f"Attacchi pericolosi 2°T: {attacchi_pericolosi_casa_2t}-{attacchi_pericolosi_ospite_2t}\n"
                        f"Tiri in porta 2°T: {tiri_porta_2t}-{tiri_porta_2t_ospite}\n"
                        f"Tiri fuori 2°T: {tiri_fuori_2t}-{tiri_fuori_2t_ospite}\n"
                        f"Attacchi pericolosi 1°T: {ht_shots_on[match_id]['attacchi_pericolosi_casa']}-{ht_shots_on[match_id]['attacchi_pericolosi_ospite']}\n"
                        f"Tiri in porta 1°T: {ht_shots_on[match_id]['tiri_porta_casa']}-{ht_shots_on[match_id]['tiri_porta_ospite']}\n"
                        f"Tiri fuori 1°T: {ht_shots_on[match_id]['tiri_fuori_casa']}-{ht_shots_on[match_id]['tiri_fuori_ospite']}\n"
                        f"Tiri in porta live: {on_h} - {on_a}\n"
                        f"Tiri fuori live: {off_h} - {off_a}\n"
                        f"Risultato 1°T: {hf_hg}-{hf_ag}\n"
                        f"Risultato live: {hg} - {ag}\n\n"
                        f"✅ OVER {over_line:.1f} a Minuto 85\n"
                        "🔴 GIOCARE 10 💶\n"
                        "------------------------\n"
                        "🔵 QUOTA MINIMA → 1.40\n"
                    )
                    send_msg(msg)                    
                    state["r2"] = True
                    
                # ================= ⚽ GIOCA PAREGGIO PRIMO TEMPO =================
                # CONTROLLO RISULTATO SOLO REGOLA 5
                if match_id in ht_shots_on and not state["r3_result_changed"]:
                    if (
                        hg != ht_shots_on[match_id]["risultato_pt_casa"]
                        or ag != ht_shots_on[match_id]["risultato_pt_ospite"]
                    ):
                        state["r3_result_changed"] = True
                if (
                    not state["r3"]                 # non ancora mandato
                    and not state["r3_result_changed"]  # risultato non cambiato
                    and not is_female_match(sex, home, away)   # solo maschi
                    and handi_val is not None
                    and red_h == 0
                    and red_a == 0
                    and -1.0 <= handi_val <= +1.0
                    and ish == "1"
                    and 55 <= minute <= 60
                    and f"{hf_hg}-{hf_ag}" in (
                        "0-1",
                        "1-0",
                        "1-1",
                        "1-2",
                        "2-1"
                    )
                    and datt_h >= 0                 # attacchi pericolosi casa
                    and match_id in ht_shots_on
                    and on_h >= ht_shots_on[match_id]["tiri_porta_casa"] + 1      # Tiri in porta casa 2°T
                    and on_a >= ht_shots_on[match_id]["tiri_porta_ospite"] + 2    # Tiri in porta ospite 2°T
                    and off_h >= ht_shots_on[match_id]["tiri_fuori_casa"] + 0     # Tiri fuori casa 2°T
                    and off_a >= ht_shots_on[match_id]["tiri_fuori_ospite"] + 0   # Tiri fuori ospite 2°T
                    and (on_h - ht_shots_on[match_id]["tiri_porta_casa"]) + (off_h - ht_shots_on[match_id]["tiri_fuori_casa"]) >= 3      # Tiri totali casa 2°T
                    and (on_a - ht_shots_on[match_id]["tiri_porta_ospite"]) + (off_a - ht_shots_on[match_id]["tiri_fuori_ospite"]) >= 3  # Tiri totali ospite 2°T
                    and ht_shots_on[match_id]["tiri_porta_casa"] >= 2             # Tiri in porta casa 1°T
                    and ht_shots_on[match_id]["tiri_porta_ospite"] >= 2           # Tiri in porta ospite 1°T
                    and off_h >= 0                   # tiri fuori casa
                    and tot_shots_h >= 0             # tiri totali casa
                    and isinstance(p_goal, list)
                    and len(p_goal) == 1
                    and max(float(x.strip()) for x in p_goal[0].split(",")) >= 3.0
                    and isinstance(p_asian, list)
                    and len(p_asian) == 1
                    and -1.0 <= min(float(x.strip()) for x in p_asian[0].split(",")) <= +1.0
                ):
                    tiri_porta_2t = on_h - ht_shots_on[match_id]["tiri_porta_casa"]
                    tiri_porta_2t_ospite = on_a - ht_shots_on[match_id]["tiri_porta_ospite"]
                    tiri_fuori_2t = off_h - ht_shots_on[match_id]["tiri_fuori_casa"]
                    tiri_fuori_2t_ospite = off_a - ht_shots_on[match_id]["tiri_fuori_ospite"]
                    over_line = hg + ag + 0.5
                    msg = (
                        "⚽ GIOCA PAREGGIO PRIMO TEMPO\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n"
                        "🔴 GIOCARE 10 💶\n\n"
                        f"Lega: {league}\n"
                        f"Partita: {home} vs {away}\n"
                        f"Ora inizio: {start}\n\n"
                        f"Minuto: {minute}' Secondo Tempo\n"
                        f"Handicap live: {handi_raw}\n\n"
                        f"Handicap iniziale: {p_asian}\n"
                        f"Gol line: {p_goal}\n"
                        f"Attacchi peric. live: {datt_h} - {datt_a}\n"
                        f"Tiri in porta 2°T: {tiri_porta_2t}-{tiri_porta_2t_ospite}\n"
                        f"Tiri fuori 2°T: {tiri_fuori_2t}-{tiri_fuori_2t_ospite}\n"
                        f"Tiri in porta live: {on_h} - {on_a}\n"
                        f"Tiri fuori live: {off_h} - {off_a}\n"
                        f"Risultato 1°T: {hf_hg}-{hf_ag}\n"
                        f"Risultato live: {hg} - {ag}\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n"
                        "🔴 GIOCARE 10 💶\n"
                        "------------------------\n"
                        "🔵 QUOTA MINIMA → 1.40\n"
                    )
                    send_msg(msg)
                    state["r3"] = True


                # ================= ⚽️ GIOCA 13 TIRI IN PORTA AL 62° =================
                # CONTROLLO RISULTATO SOLO REGOLA 5
                if match_id in ht_shots_on and not state["r4_result_changed"]:
                    if (
                        hg != ht_shots_on[match_id]["risultato_pt_casa"]
                        or ag != ht_shots_on[match_id]["risultato_pt_ospite"]
                    ):
                        state["r4_result_changed"] = True
                if (
                    not state["r4"]                 # non ancora mandato
                    and not state["r4_result_changed"]  # risultato non cambiato
                    and not is_female_match(sex, home, away)   # solo maschi
                    and handi_val is not None
                    and red_h == 0
                    and red_a == 0
                    and -1.0 <= handi_val <= +1.0
                    and ish == "1"
                    and 56 <= minute <= 62
                    and f"{hf_hg}-{hf_ag}" in (
                        "0-0",
                        "0-1",
                        "1-0",
                        "1-1",
                        "1-2",
                        "2-1"
                    )
                    and match_id in ht_shots_on
                    and on_h >= ht_shots_on[match_id]["tiri_porta_casa"] + 1        # Tiri in porta casa 2°T
                    and on_a >= ht_shots_on[match_id]["tiri_porta_ospite"] + 1      # Tiri in porta ospite 2°T
                    and off_h >= ht_shots_on[match_id]["tiri_fuori_casa"] + 0       # Tiri fuori casa 2°T
                    and off_a >= ht_shots_on[match_id]["tiri_fuori_ospite"] + 0     # Tiri fuori ospite 2°T
                    and ht_shots_on[match_id]["tiri_porta_casa"] >= 2               # Tiri in porta casa 1°T
                    and ht_shots_on[match_id]["tiri_porta_ospite"] >= 2             # Tiri in porta ospite 1°T
                    and datt_h >= 4                # attacchi pericolosi casa live
                    and (on_h + on_a) >= 13        # tiri in porta casa e ospite live
                    and on_h >= 5                  # tiri in porta casa live
                    and on_a >= 4                  # tiri in porta ospite live
                    and off_h >= 0                 # tiri fuori porta casa live
                    and tot_shots_h >= 1           # tiri totali casa live
                    and isinstance(p_goal, list)
                    and len(p_goal) == 1
                    and max(float(x.strip()) for x in p_goal[0].split(",")) >= 3.0
                    and isinstance(p_asian, list)
                    and len(p_asian) == 1
                    and -1.0 <= min(float(x.strip()) for x in p_asian[0].split(",")) <= +1.0
                ):
                    tiri_porta_2t = on_h - ht_shots_on[match_id]["tiri_porta_casa"]
                    tiri_porta_2t_ospite = on_a - ht_shots_on[match_id]["tiri_porta_ospite"]
                    tiri_fuori_2t = off_h - ht_shots_on[match_id]["tiri_fuori_casa"]
                    tiri_fuori_2t_ospite = off_a - ht_shots_on[match_id]["tiri_fuori_ospite"]
                    over_line = hg + ag + 0.5
                    msg = (
                        "⚽️ GIOCA 13 TIRI IN PORTA AL 62°\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n"
                        "🔴 GIOCARE 10 💶\n\n"
                        f"Lega: {league}\n"
                        f"Partita: {home} vs {away}\n"
                        f"Ora inizio: {start}\n\n"
                        f"Minuto: {minute}' Secondo Tempo\n"
                        f"Handicap live: {handi_raw}\n\n"
                        f"Handicap iniziale: {p_asian}\n"
                        f"Gol line: {p_goal}\n"
                        f"Attacchi peric. live: {datt_h} - {datt_a}\n"
                        f"Tiri in porta 2°T: {tiri_porta_2t}-{tiri_porta_2t_ospite}\n"
                        f"Tiri fuori 2°T: {tiri_fuori_2t}-{tiri_fuori_2t_ospite}\n"
                        f"Tiri in porta live: {on_h} - {on_a}\n"
                        f"Tiri fuori live: {off_h} - {off_a}\n"
                        f"Risultato 1°T: {hf_hg}-{hf_ag}\n"
                        f"Risultato live: {hg} - {ag}\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n"
                        "🔴 GIOCARE 10 💶\n"
                        "------------------------\n"
                        "🔵 QUOTA MINIMA → 1.40\n"
                    )
                    send_msg(msg)                    
                    state["r4"] = True

                # ================= ⚽ GIOCA PAREGGIO PRIMO TEMPO =================
                # CONTROLLO RISULTATO SOLO REGOLA 5
                if match_id in ht_shots_on and not state["r5_result_changed"]:
                    if (
                        hg != ht_shots_on[match_id]["risultato_pt_casa"]
                        or ag != ht_shots_on[match_id]["risultato_pt_ospite"]
                    ):
                        state["r5_result_changed"] = True
                if (
                    not state["r5"]                 # non ancora mandato
                    and not state["r5_result_changed"]  # risultato non cambiato
                    and not is_female_match(sex, home, away)   # solo maschi
                    and handi_val is not None
                    and red_h == 0
                    and red_a == 0
                    and -1.0 <= handi_val <= +1.0
                    and ish == "1"
                    and 55 <= minute <= 60
                    and f"{hf_hg}-{hf_ag}" in (
                        "0-1",
                        "1-0",
                        "1-1",
                        "1-2",
                        "2-1"
                    )
                    and datt_h >= 99                                              # attacchi pericolosi casa
                    and match_id in ht_shots_on
                    and on_h >= ht_shots_on[match_id]["tiri_porta_casa"] + 1      # Tiri in porta casa 2°T
                    and on_a >= ht_shots_on[match_id]["tiri_porta_ospite"] + 2    # Tiri in porta ospite 2°T
                    and off_h >= ht_shots_on[match_id]["tiri_fuori_casa"] + 0     # Tiri fuori casa 2°T
                    and off_a >= ht_shots_on[match_id]["tiri_fuori_ospite"] + 0   # Tiri fuori ospite 2°T
                    and (on_h - ht_shots_on[match_id]["tiri_porta_casa"]) + (off_h - ht_shots_on[match_id]["tiri_fuori_casa"]) >= 3      # Tiri totali casa 2°T
                    and (on_a - ht_shots_on[match_id]["tiri_porta_ospite"]) + (off_a - ht_shots_on[match_id]["tiri_fuori_ospite"]) >= 3  # Tiri totali ospite 2°T
                    and ht_shots_on[match_id]["tiri_porta_casa"] >= 2             # Tiri in porta casa 1°T
                    and ht_shots_on[match_id]["tiri_porta_ospite"] >= 2           # Tiri in porta ospite 1°T
                    and off_h >= 0                   # tiri fuori casa live
                    and tot_shots_h >= 0             # tiri totali casa live
                    and isinstance(p_goal, list)
                    and len(p_goal) == 1
                    and max(float(x.strip()) for x in p_goal[0].split(",")) >= 3.0
                    and isinstance(p_asian, list)
                    and len(p_asian) == 1
                    and -1.0 <= min(float(x.strip()) for x in p_asian[0].split(",")) <= +1.0
                ):
                    tiri_porta_2t = on_h - ht_shots_on[match_id]["tiri_porta_casa"]
                    tiri_porta_2t_ospite = on_a - ht_shots_on[match_id]["tiri_porta_ospite"]
                    tiri_fuori_2t = off_h - ht_shots_on[match_id]["tiri_fuori_casa"]
                    tiri_fuori_2t_ospite = off_a - ht_shots_on[match_id]["tiri_fuori_ospite"]
                    over_line = hg + ag + 0.5
                    msg = (
                        "⚽ GIOCA PAREGGIO PRIMO TEMPO\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n"
                        "🔴 GIOCARE 10 💶\n\n"
                        f"Lega: {league}\n"
                        f"Partita: {home} vs {away}\n"
                        f"Ora inizio: {start}\n\n"
                        f"Minuto: {minute}' Secondo Tempo\n"
                        f"Handicap live: {handi_raw}\n\n"
                        f"Handicap iniziale: {p_asian}\n"
                        f"Gol line: {p_goal}\n"
                        f"Attacchi peric. live: {datt_h} - {datt_a}\n"
                        f"Tiri in porta 2°T: {tiri_porta_2t}-{tiri_porta_2t_ospite}\n"
                        f"Tiri fuori 2°T: {tiri_fuori_2t}-{tiri_fuori_2t_ospite}\n"
                        f"Tiri in porta live: {on_h} - {on_a}\n"
                        f"Tiri fuori live: {off_h} - {off_a}\n"
                        f"Risultato 1°T: {hf_hg}-{hf_ag}\n"
                        f"Risultato live: {hg} - {ag}\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n"
                        "🔴 GIOCARE 10 💶\n"
                        "------------------------\n"
                        "🔵 QUOTA MINIMA → 1.40\n"
                    )
                    send_msg(msg)                    
                    state["r5"] = True

                # ================= ⚽️ GIOCA 12 TIRI IN PORTA FAVORITA =================
                # CONTROLLO RISULTATO SOLO REGOLA 5
                if match_id in ht_shots_on and not state["r6_result_changed"]:
                    if (
                        hg != ht_shots_on[match_id]["risultato_pt_casa"]
                        or ag != ht_shots_on[match_id]["risultato_pt_ospite"]
                    ):
                        state["r6_result_changed"] = True

                # CALCOLO ATTACCHI PERICOLOSI SECONDO TEMPO
                attacchi_pericolosi_casa_2t = 0
                attacchi_pericolosi_ospite_2t = 0

                if match_id in ht_shots_on:
                    base_dang_h = ht_shots_on[match_id]["attacchi_pericolosi_casa"]
                    base_dang_a = ht_shots_on[match_id]["attacchi_pericolosi_ospite"]

                    if base_dang_h is not None:
                        attacchi_pericolosi_casa_2t = datt_h - base_dang_h

                    if base_dang_a is not None:
                        attacchi_pericolosi_ospite_2t = datt_a - base_dang_a
                if (
                    not state["r6"]                 # non ancora mandato
                    and not state["r6_result_changed"]  # risultato non cambiato
                    and not is_female_match(sex, home, away)   # solo maschi
                    and handi_val is not None
                    and red_h == 0
                    and red_a == 0
                    and -2.5 <= handi_val <= -0.0
                    and ish == "1"
                    and 55 <= minute <= 62
                    and f"{hf_hg}-{hf_ag}" in (
                        "1-1",
                        "0-0"
                    )
                    and match_id in ht_shots_on
                    and attacchi_pericolosi_casa_2t >= 1                           # Attacchi pericolosi casa 2°T
                    and attacchi_pericolosi_ospite_2t >= 0                         # Attacchi pericolosi ospite 2°T
                    and on_h >= ht_shots_on[match_id]["tiri_porta_casa"] + 1       # Tiri in porta casa 2°T
                    and on_a >= ht_shots_on[match_id]["tiri_porta_ospite"] + 0     # Tiri in porta ospite 2°T
                    and off_h >= ht_shots_on[match_id]["tiri_fuori_casa"] + 0      # Tiri fuori casa 2°T
                    and off_a >= ht_shots_on[match_id]["tiri_fuori_ospite"] + 0    # Tiri fuori ospite 2°T
                    and ht_shots_on[match_id]["tiri_porta_casa"] >= 2              # Tiri in porta casa 1°T
                    and ht_shots_on[match_id]["tiri_porta_ospite"] >= 2            # Tiri in porta ospite 1°T
                    and datt_h >= 4                # attacchi pericolosi casa live
                    and (on_h + on_a) >= 12        # tiri in porta casa e ospite live
                    and on_h >= 5                  # tiri in porta casa live
                    and on_a >= 4                  # tiri in porta ospite live
                    and off_h >= 0                 # tiri fuori porta casa live
                    and tot_shots_h >= 1           # tiri totali casa live
                    and isinstance(p_goal, list)
                    and len(p_goal) == 1
                    and max(float(x.strip()) for x in p_goal[0].split(",")) >= 3.5
                    and isinstance(p_asian, list)
                    and len(p_asian) == 1
                    and min(float(x.strip()) for x in p_asian[0].split(",")) <= -2.0
                ):
                    tiri_porta_2t = on_h - ht_shots_on[match_id]["tiri_porta_casa"]
                    tiri_porta_2t_ospite = on_a - ht_shots_on[match_id]["tiri_porta_ospite"]
                    tiri_fuori_2t = off_h - ht_shots_on[match_id]["tiri_fuori_casa"]
                    tiri_fuori_2t_ospite = off_a - ht_shots_on[match_id]["tiri_fuori_ospite"]
                    over_line = hg + ag + 0.5
                    msg = (
                        "⚽️ GIOCA 12 TIRI IN PORTA FAVORITA\n\n"
                        f"✅ OVER {over_line:.1f} al Minuto 85\n"
                        "🔴 GIOCARE 10 💶\n\n"
                        f"Lega: {league}\n"
                        f"Partita: {home} vs {away}\n"
                        f"Ora inizio: {start}\n\n"
                        f"Minuto: {minute}' Secondo Tempo\n"
                        f"Handicap live: {handi_raw}\n\n"
                        f"Handicap iniziale: {p_asian}\n"
                        f"Gol line: {p_goal}\n"
                        f"Attacchi peric. live: {datt_h} - {datt_a}\n"
                        f"Attacchi pericolosi 2°T: {attacchi_pericolosi_casa_2t}-{attacchi_pericolosi_ospite_2t}\n"
                        f"Tiri in porta 2°T: {tiri_porta_2t}-{tiri_porta_2t_ospite}\n"
                        f"Tiri fuori 2°T: {tiri_fuori_2t}-{tiri_fuori_2t_ospite}\n"
                        f"Tiri in porta live: {on_h} - {on_a}\n"
                        f"Tiri fuori live: {off_h} - {off_a}\n"
                        f"Risultato 1°T: {hf_hg}-{hf_ag}\n"
                        f"Risultato live: {hg} - {ag}\n\n"
                        f"✅ OVER {over_line:.1f} al Minuto 85\n"
                        "🔴 GIOCARE 10 💶\n"
                        "------------------------\n"
                        "🔵 QUOTA MINIMA → 1.40\n"
                    )
                    send_msg(msg)                    
                    state["r6"] = True

                # =============== ⚽️ FAVORITA CASA PAREGGIA ===============
                # Solo MASCHILI, casa -1.0..-2.5, minuto 59,
                # risultati ammessi, pericolosi >= 0,
                # tiri in porta >= 0, tiri totali >= 0
                if (
                    not state["r7"]                      # non ancora mandato
                    and not is_female_match(sex, home, away)   # solo maschi
                    and handi_val is not None
                    and -3.5 <= handi_val <= -0.5
                    and red_h == 0
                    and red_a == 0
                    and minute in [44]
                    and (hg, ag) in [
                        (0,0),(1,1)
                    ]  
                    and datt_h >= 99
                    and on_h >= 0
                    and off_h >= 0                 # tiri fuori porta casa
                    and tot_shots_h >= 1
                    and isinstance(p_goal, list)
                    and len(p_goal) == 1
                    and max(float(x.strip()) for x in p_goal[0].split(",")) >= 3.0
                    and isinstance(p_asian, list)
                    and len(p_asian) == 1
                    and min(float(x.strip()) for x in p_asian[0].split(",")) <= -2.0
                ):
                    over_line = hg + ag + 0.5
                    msg = (
                        "⚽️ FAVORITA CASA PAREGGIA\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n\n"
                        f"Lega: {league}\n"
                        f"Partita: {home} vs {away}\n"
                        f"Ora inizio: {start}\n\n"
                        f"Minuto: {minute}'\n"
                        f"Handicap live: {handi_raw}\n\n"
                        f"Handicap iniziale: {p_asian}\n"\
                        f"Gol line: {p_goal}\n"
                        f"Attacchi pericolosi: {datt_h} - {datt_a}\n"
                        f"Tiri in porta: {on_h} - {on_a}\n"
                        f"Tiri fuori: {off_h} - {off_a}\n"
                        f"Risultato 1°T: {hf_hg}-{hf_ag}\n"
                        f"Risultato attuale: {hg} - {ag}\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n"
                        "------------------------\n"
                        "🔵 QUOTA MINIMA → 1.40\n"
                    )
                    send_msg(msg)
                    state["r7"] = True

                # =============== ⚽️ 13 TIRI IN PORTA AL 62° ===============
                # Solo MASCHILI, casa -1.0..-2.5, minuto 59,
                # risultati ammessi, pericolosi >= 0,
                # tiri in porta >= 0, tiri totali >= 0
                if (
                    not state["r8"]                      # non ancora mandato
                    and not is_female_match(sex, home, away)   # solo maschi
                    and handi_val is not None
                    and -3.0 <= handi_val <= +0.5
                    and red_h == 0
                    and red_a == 0
                    and minute in [62]
                    and ish == "1"
                    and (
                        f"{hf_hg}-{hf_ag}" == "1-1" or
                        f"{hf_hg}-{hf_ag}" == "9-9"
                    )
                    and (hg, ag) in [
                        (1,1)
                    ]    
                    and datt_h >= 99              # attacchi pericolosi casa
                    and (on_h + on_a) >= 13        # tiri in porta casa e ospite
                    and on_h >= 5 
                    and on_a >= 4                  # tiri in porta casa
                    and off_h >= 0                 # tiri fuori porta casa
                    and tot_shots_h >= 1
                    and isinstance(p_goal, list)
                    and len(p_goal) == 1
                    and max(float(x.strip()) for x in p_goal[0].split(",")) >= 3.0
                    and isinstance(p_asian, list)
                    and len(p_asian) == 1
                    and -1.0 <= min(float(x.strip()) for x in p_asian[0].split(",")) <= +1.0
                ):
                    over_line = hg + ag + 0.5
                    msg = (
                        "⚽️ GIOCA 13 TIRI IN PORTA AL 62°\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n"
                        "🔴 GIOCARE 10 💶\n\n"
                        f"Lega: {league}\n"
                        f"Partita: {home} vs {away}\n"
                        f"Ora inizio: {start}\n\n"
                        f"Minuto: {minute}' Secondo Tempo\n"
                        f"Handicap live: {handi_raw}\n\n"
                        f"Handicap iniziale: {p_asian}\n"
                        f"Gol line: {p_goal}\n"
                        f"Attacchi pericolosi: {datt_h} - {datt_a}\n"
                        f"Tiri in porta: {on_h} - {on_a}\n"
                        f"Tiri fuori: {off_h} - {off_a}\n"
                        f"Risultato 1°T: {hf_hg}-{hf_ag}\n"
                        f"Risultato attuale: {hg} - {ag}\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n"
                        "🔴 GIOCARE 10 💶\n"
                        "------------------------\n"
                        "🔵 QUOTA MINIMA → 1.40\n"
                    )
                    send_msg(msg)
                    state["r8"] = True

                # ================= ⚽ GIOCA FAVORITA PAREGGIA 0-0 =================
                # CONTROLLO RISULTATO SOLO REGOLA 5
                if match_id in ht_shots_on and not state["r9_result_changed"]:
                    if (
                        hg != ht_shots_on[match_id]["risultato_pt_casa"]
                        or ag != ht_shots_on[match_id]["risultato_pt_ospite"]
                    ):
                        state["r9_result_changed"] = True

                # CALCOLO ATTACCHI PERICOLOSI SECONDO TEMPO
                attacchi_pericolosi_casa_2t = 0
                attacchi_pericolosi_ospite_2t = 0

                if match_id in ht_shots_on:
                    base_dang_h = ht_shots_on[match_id]["attacchi_pericolosi_casa"]
                    base_dang_a = ht_shots_on[match_id]["attacchi_pericolosi_ospite"]

                    if base_dang_h is not None:
                        attacchi_pericolosi_casa_2t = datt_h - base_dang_h

                    if base_dang_a is not None:
                        attacchi_pericolosi_ospite_2t = datt_a - base_dang_a
                if (
                    not state["r9"]                 # non ancora mandato
                    and not state["r9_result_changed"]  # risultato non cambiato
                    and not is_female_match(sex, home, away)   # solo maschi
                    and handi_val is not None
                    and red_h == 0
                    and red_a == 0
                    and -2.5 <= handi_val <= -0.0
                    and ish == "1"
                    and 55 <= minute <= 60
                    and f"{hf_hg}-{hf_ag}" in (
                        "0-0",
                        "9-9"
                    )
                    and match_id in ht_shots_on
                    and attacchi_pericolosi_casa_2t >= 14                           # Attacchi pericolosi casa 2°T
                    and attacchi_pericolosi_ospite_2t >= 0                          # Attacchi pericolosi ospite 2°T
                    and on_h >= ht_shots_on[match_id]["tiri_porta_casa"] + 2        # Tiri in porta casa 2°T
                    and on_a >= ht_shots_on[match_id]["tiri_porta_ospite"] + 0      # Tiri in porta ospite 2°T
                    and off_h >= ht_shots_on[match_id]["tiri_fuori_casa"] + 0       # Tiri fuori casa 2°T
                    and off_a >= ht_shots_on[match_id]["tiri_fuori_ospite"] + 0     # Tiri fuori ospite 2°T
                    and (on_h - ht_shots_on[match_id]["tiri_porta_casa"]) + (off_h - ht_shots_on[match_id]["tiri_fuori_casa"]) >= 4      # Tiri totali casa 2°T
                    and (on_a - ht_shots_on[match_id]["tiri_porta_ospite"]) + (off_a - ht_shots_on[match_id]["tiri_fuori_ospite"]) >= 0  # Tiri totali ospite 2°T
                    and ht_shots_on[match_id]["attacchi_pericolosi_casa"] >= 30     # Attacchi pericolosi casa 1°T
                    and ht_shots_on[match_id]["attacchi_pericolosi_ospite"] >= 0    # Attacchi pericolosi ospite 1°T
                    and ht_shots_on[match_id]["tiri_porta_casa"] >= 2               # Tiri in porta casa 1°T
                    and ht_shots_on[match_id]["tiri_porta_ospite"] >= 0             # Tiri in porta ospite 1°T
                    and ht_shots_on[match_id]["tiri_totali_casa"] >= 4              # Tiri totali casa 1°T
                    and ht_shots_on[match_id]["tiri_totali_ospite"] >= 0            # Tiri totali ospite 1°T
                    and off_h >= 0                   # tiri fuori casa live
                    and tot_shots_h >= 0             # tiri totali casa live
                    and isinstance(p_goal, list)
                    and len(p_goal) == 1
                    and max(float(x.strip()) for x in p_goal[0].split(",")) >= 3.0
                    and isinstance(p_asian, list)
                    and len(p_asian) == 1
                    and min(float(x.strip()) for x in p_asian[0].split(",")) <= -2.0
                ):
                    tiri_porta_2t = on_h - ht_shots_on[match_id]["tiri_porta_casa"]
                    tiri_porta_2t_ospite = on_a - ht_shots_on[match_id]["tiri_porta_ospite"]
                    tiri_fuori_2t = off_h - ht_shots_on[match_id]["tiri_fuori_casa"]
                    tiri_fuori_2t_ospite = off_a - ht_shots_on[match_id]["tiri_fuori_ospite"]
                    over_line = hg + ag + 0.5
                    msg = (
                        "⚽ GIOCA FAVORITA PAREGGIA\n\n"
                        f"✅ OVER {over_line:.1f} al Minuto 85\n"
                        "🔴 GIOCARE 25 💶\n\n"
                        f"Lega: {league}\n"
                        f"Partita: {home} vs {away}\n"
                        f"Ora inizio: {start}\n\n"
                        f"Minuto: {minute}' Secondo Tempo\n"
                        f"Handicap live: {handi_raw}\n\n"
                        f"Handicap iniziale: {p_asian}\n"
                        f"Gol line: {p_goal}\n"
                        f"Attacchi peric. live: {datt_h} - {datt_a}\n"
                        f"Attacchi pericolosi 2°T: {attacchi_pericolosi_casa_2t}-{attacchi_pericolosi_ospite_2t}\n"
                        f"Tiri in porta 2°T: {tiri_porta_2t}-{tiri_porta_2t_ospite}\n"
                        f"Tiri fuori 2°T: {tiri_fuori_2t}-{tiri_fuori_2t_ospite}\n"
                        f"Attacchi pericolosi 1°T: {ht_shots_on[match_id]['attacchi_pericolosi_casa']}-{ht_shots_on[match_id]['attacchi_pericolosi_ospite']}\n"
                        f"Tiri in porta 1°T: {ht_shots_on[match_id]['tiri_porta_casa']}-{ht_shots_on[match_id]['tiri_porta_ospite']}\n"
                        f"Tiri fuori 1°T: {ht_shots_on[match_id]['tiri_fuori_casa']}-{ht_shots_on[match_id]['tiri_fuori_ospite']}\n"
                        f"Tiri in porta live: {on_h} - {on_a}\n"
                        f"Tiri fuori live: {off_h} - {off_a}\n"
                        f"Risultato 1°T: {hf_hg}-{hf_ag}\n"
                        f"Risultato live: {hg} - {ag}\n\n"
                        f"✅ OVER {over_line:.1f} al Minuto 85\n"
                        "🔴 GIOCARE 25 💶\n"
                        "------------------------\n"
                        "🔵 QUOTA MINIMA → 1.40\n"
                    )
                    send_msg(msg)                    
                    state["r9"] = True

                # =============== ⚽️ FAVORITA CASA PERDE ===============
                # Solo MASCHILI, casa -1.0..-2.5, minuto 59,
                # risultati ammessi, pericolosi >= 0,
                # tiri in porta >= 0, tiri totali >= 0
                if (
                    not state["r10"]                      # non ancora mandato
                    and not is_female_match(sex, home, away)   # solo maschi
                    and handi_val is not None
                    and -3.5 <= handi_val <= -0.0
                    and red_h == 0
                    and red_a == 0
                    and ish == "0"
                    and minute in [44]
                    and (
                        f"{hf_hg}-{hf_ag}" == "1-2" or
                        f"{hf_hg}-{hf_ag}" == "0-1"
                    )
                    and datt_h >= 99
                    and on_h >= 0
                    and off_h >= 0                 # tiri fuori porta casa
                    and tot_shots_h >= 1
                    and isinstance(p_goal, list)
                    and len(p_goal) == 1
                    and max(float(x.strip()) for x in p_goal[0].split(",")) >= 3.5
                    and isinstance(p_asian, list)
                    and len(p_asian) == 1
                    and min(float(x.strip()) for x in p_asian[0].split(",")) <= -2.0
                ):
                    over_line = hg + ag + 0.5
                    msg = (
                        "⚽️ FAVORITA CASA PERDE\n\n"
                        f"✅ OVER {over_line:.1f} al Minuto 85\n\n"
                        f"Lega: {league}\n"
                        f"Partita: {home} vs {away}\n"
                        f"Ora inizio: {start}\n\n"
                        f"Minuto: {minute}'\n"
                        f"Handicap live: {handi_raw}\n\n"
                        f"Handicap iniziale: {p_asian}\n"
                        f"Gol line: {p_goal}\n"
                        f"Attacchi pericolosi: {datt_h} - {datt_a}\n"
                        f"Tiri in porta: {on_h} - {on_a}\n"
                        f"Tiri fuori: {off_h} - {off_a}\n"
                        f"Risultato 1°T: {hf_hg}-{hf_ag}\n"
                        f"Risultato attuale: {hg} - {ag}\n\n"
                        f"✅ OVER {over_line:.1f} al Minuto 85\n"
                        "------------------------\n"
                        "🔵 QUOTA MINIMA → 1.40\n"
                    )
                    send_msg(msg)
                    state["r10"] = True

                # ================= ⚽ GIOCA FAVORITA PAREGGIA 1-1 =================
                # CONTROLLO RISULTATO SOLO REGOLA 5
                if match_id in ht_shots_on and not state["r11_result_changed"]:
                    if (
                        hg != ht_shots_on[match_id]["risultato_pt_casa"]
                        or ag != ht_shots_on[match_id]["risultato_pt_ospite"]
                    ):
                        state["r11_result_changed"] = True

                # CALCOLO ATTACCHI PERICOLOSI SECONDO TEMPO
                attacchi_pericolosi_casa_2t = 0
                attacchi_pericolosi_ospite_2t = 0

                if match_id in ht_shots_on:
                    base_dang_h = ht_shots_on[match_id]["attacchi_pericolosi_casa"]
                    base_dang_a = ht_shots_on[match_id]["attacchi_pericolosi_ospite"]

                    if base_dang_h is not None:
                        attacchi_pericolosi_casa_2t = datt_h - base_dang_h

                    if base_dang_a is not None:
                        attacchi_pericolosi_ospite_2t = datt_a - base_dang_a
                if (
                    not state["r11"]                 # non ancora mandato
                    and not state["r11_result_changed"]  # risultato non cambiato
                    and not is_female_match(sex, home, away)   # solo maschi
                    and handi_val is not None
                    and red_h == 0
                    and red_a == 0
                    and -2.5 <= handi_val <= -0.0
                    and ish == "1"
                    and 55 <= minute <= 60
                    and f"{hf_hg}-{hf_ag}" in (
                        "1-1",
                        "2-2"
                    )
                    and match_id in ht_shots_on
                    and attacchi_pericolosi_casa_2t >= 13                          # Attacchi pericolosi casa 2° tempo
                    and attacchi_pericolosi_ospite_2t >= 0                         # Attacchi pericolosi ospite 2° tempo
                    and on_h >= ht_shots_on[match_id]["tiri_porta_casa"] + 2       # Tiri in porta casa 2° tempo
                    and on_a >= ht_shots_on[match_id]["tiri_porta_ospite"] + 0     # Tiri in porta ospite 2° tempo
                    and off_h >= ht_shots_on[match_id]["tiri_fuori_casa"] + 0      # Tiri fuori casa 2° tempo
                    and off_a >= ht_shots_on[match_id]["tiri_fuori_ospite"] + 0    # Tiri fuori ospite 2° tempo
                    and (on_h - ht_shots_on[match_id]["tiri_porta_casa"]) + (off_h - ht_shots_on[match_id]["tiri_fuori_casa"]) >= 4      # Tiri totali casa 2°T
                    and (on_a - ht_shots_on[match_id]["tiri_porta_ospite"]) + (off_a - ht_shots_on[match_id]["tiri_fuori_ospite"]) >= 0  # Tiri totali ospite 2°T
                    and ht_shots_on[match_id]["attacchi_pericolosi_casa"] >= 30     # Attacchi pericolosi casa 1°T
                    and ht_shots_on[match_id]["attacchi_pericolosi_ospite"] >= 0    # Attacchi pericolosi ospite 1°T
                    and ht_shots_on[match_id]["tiri_porta_casa"] >= 2              # Tiri in porta casa 1° tempo
                    and ht_shots_on[match_id]["tiri_porta_ospite"] >= 0            # Tiri in porta ospite 1° tempo
                    and ht_shots_on[match_id]["tiri_totali_casa"] >= 4             # Tiri totali casa 1° tempo
                    and ht_shots_on[match_id]["tiri_totali_ospite"] >= 0           # Tiri totali ospite 1° tempo
                    and off_h >= 0                   # tiri fuori casa
                    and tot_shots_h >= 0             # tiri totali casa
                    and isinstance(p_goal, list)
                    and len(p_goal) == 1
                    and max(float(x.strip()) for x in p_goal[0].split(",")) >= 3.0
                    and isinstance(p_asian, list)
                    and len(p_asian) == 1
                    and min(float(x.strip()) for x in p_asian[0].split(",")) <= -2.0
                ):
                    tiri_porta_2t = on_h - ht_shots_on[match_id]["tiri_porta_casa"]
                    tiri_porta_2t_ospite = on_a - ht_shots_on[match_id]["tiri_porta_ospite"]
                    tiri_fuori_2t = off_h - ht_shots_on[match_id]["tiri_fuori_casa"]
                    tiri_fuori_2t_ospite = off_a - ht_shots_on[match_id]["tiri_fuori_ospite"]
                    over_line = hg + ag + 0.5
                    msg = (
                        "⚽ GIOCA FAVORITA PAREGGIA\n\n"
                        f"✅ OVER {over_line:.1f} al Minuto 85\n"
                        "🔴 GIOCARE 25 💶\n\n"
                        f"Lega: {league}\n"
                        f"Partita: {home} vs {away}\n"
                        f"Ora inizio: {start}\n\n"
                        f"Minuto: {minute}' Secondo Tempo\n"
                        f"Handicap live: {handi_raw}\n\n"
                        f"Handicap iniziale: {p_asian}\n"
                        f"Gol line: {p_goal}\n"
                        f"Attacchi peric. live: {datt_h} - {datt_a}\n"
                        f"Attacchi pericolosi 2°T: {attacchi_pericolosi_casa_2t}-{attacchi_pericolosi_ospite_2t}\n"
                        f"Tiri in porta 2°T: {tiri_porta_2t}-{tiri_porta_2t_ospite}\n"
                        f"Tiri fuori 2°T: {tiri_fuori_2t}-{tiri_fuori_2t_ospite}\n"
                        f"Attacchi pericolosi 1°T: {ht_shots_on[match_id]['attacchi_pericolosi_casa']}-{ht_shots_on[match_id]['attacchi_pericolosi_ospite']}\n"
                        f"Tiri in porta 1°T: {ht_shots_on[match_id]['tiri_porta_casa']}-{ht_shots_on[match_id]['tiri_porta_ospite']}\n"
                        f"Tiri fuori 1°T: {ht_shots_on[match_id]['tiri_fuori_casa']}-{ht_shots_on[match_id]['tiri_fuori_ospite']}\n"
                        f"Tiri in porta live: {on_h} - {on_a}\n"
                        f"Tiri fuori live: {off_h} - {off_a}\n"
                        f"Tiri totali casa 1°T: {ht_shots_on[match_id]['tiri_totali_casa']}\n"
                        f"Risultato 1°T: {hf_hg}-{hf_ag}\n"
                        f"Risultato live: {hg} - {ag}\n\n"
                        f"✅ OVER {over_line:.1f} al Minuto 85\n"
                        "🔴 GIOCARE 25 💶\n"
                        "------------------------\n"
                        "🔵 QUOTA MINIMA → 1.40\n"
                    )
                    send_msg(msg)                    
                    state["r11"] = True

                # =============== 🚨 GIOCA 12 TIRI IN PORTA FAVORITA ===============
                # Solo MASCHILI, casa -1.0..-2.5, minuto 45,
                # risultati ammessi, attacchi pericolosi >= 30,
                # tiri in porta >= 4, tiri totali >= 0
                if (
                    not state["r12"]                      # non ancora mandato
                    and not is_female_match(sex, home, away)   # solo maschi
                    and handi_val is not None
                    and -3.0 <= handi_val <= -0.0
                    and red_h == 0
                    and red_a == 0
                    and minute in [53, 62]
                    and ish == "1"
                    and (
                        f"{hf_hg}-{hf_ag}" == "1-1" or
                        f"{hf_hg}-{hf_ag}" == "9-9"
                    )
                    and (hg, ag) in [
                        (1,1)
                    ]    
                    and datt_h >= 99              # attacchi pericolosi casa
                    and (on_h + on_a) >= 12        # tiri in porta casa e ospite
                    and on_h >= 5 
                    and on_a >= 4                  # tiri in porta casa
                    and off_h >= 0                 # tiri fuori porta casa
                    and tot_shots_h >= 1
                    and isinstance(p_goal, list)
                    and len(p_goal) == 1
                    and max(float(x.strip()) for x in p_goal[0].split(",")) >= 3.5
                    and isinstance(p_asian, list)
                    and len(p_asian) == 1
                    and min(float(x.strip()) for x in p_asian[0].split(",")) <= -2.0
                ):
                    over_line = hg + ag + 0.5
                    msg = (
                        "⚽️ GIOCA 12 TIRI IN PORTA FAVORITA\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n\n"
                        f"Lega: {league}\n"
                        f"Partita: {home} vs {away}\n"
                        f"Ora inizio: {start}\n\n"
                        f"Minuto: {minute}' Secondo Tempo\n"
                        f"Handicap live: {handi_raw}\n\n"
                        f"Handicap iniziale: {p_asian}\n"
                        f"Gol line: {p_goal}\n"
                        f"Attacchi peric. live: {datt_h} - {datt_a}\n"
                        f"Tiri in porta live: {on_h} - {on_a}\n"
                        f"Tiri fuori live: {off_h} - {off_a}\n"
                        f"Risultato 1°T: {hf_hg}-{hf_ag}\n"
                        f"Risultato live: {hg} - {ag}\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n"
                        "------------------------\n"
                        "🔵 QUOTA MINIMA → 1.40\n"
                    )
                    send_msg(msg)
                    state["r12"] = True

                # ================= ⚽ GIOCA FAVORITA CASA PERDE =================
                # CONTROLLO RISULTATO SOLO REGOLA 5
                if match_id in ht_shots_on and not state["r13_result_changed"]:
                    if (
                        hg != ht_shots_on[match_id]["risultato_pt_casa"]
                        or ag != ht_shots_on[match_id]["risultato_pt_ospite"]
                    ):
                        state["r13_result_changed"] = True

                # CALCOLO ATTACCHI PERICOLOSI SECONDO TEMPO
                attacchi_pericolosi_casa_2t = 0
                attacchi_pericolosi_ospite_2t = 0

                if match_id in ht_shots_on:
                    base_dang_h = ht_shots_on[match_id]["attacchi_pericolosi_casa"]
                    base_dang_a = ht_shots_on[match_id]["attacchi_pericolosi_ospite"]

                    if base_dang_h is not None:
                        attacchi_pericolosi_casa_2t = datt_h - base_dang_h

                    if base_dang_a is not None:
                        attacchi_pericolosi_ospite_2t = datt_a - base_dang_a
                if (
                    not state["r13"]                 # non ancora mandato
                    and not state["r13_result_changed"]  # risultato non cambiato
                    and not is_female_match(sex, home, away)   # solo maschi
                    and handi_val is not None
                    and red_h == 0
                    and red_a == 0
                    and -2.5 <= handi_val <= -0.0
                    and ish == "1"
                    and 55 <= minute <= 60
                    and f"{hf_hg}-{hf_ag}" in (
                        "0-1",
                        "1-2"
                    )
                    and match_id in ht_shots_on
                    and attacchi_pericolosi_casa_2t >= 14                             # Attacchi pericolosi casa 2°T                     
                    and attacchi_pericolosi_ospite_2t >= 0                            # Attacchi pericolosi ospite 2°T
                    and on_h >= ht_shots_on[match_id]["tiri_porta_casa"] + 3          # Tiri in porta casa 2° tempo     
                    and on_a >= ht_shots_on[match_id]["tiri_porta_ospite"] + 0        # Tiri in porta ospite 2° tempo
                    and off_h >= ht_shots_on[match_id]["tiri_fuori_casa"] + 0         # Tiri fuori casa 2° tempo
                    and off_a >= ht_shots_on[match_id]["tiri_fuori_ospite"] + 0       # Tiri fuori ospite 2° tempo
                    and (on_h - ht_shots_on[match_id]["tiri_porta_casa"]) + (off_h - ht_shots_on[match_id]["tiri_fuori_casa"]) >= 3      # Tiri totali casa 2°T
                    and (on_a - ht_shots_on[match_id]["tiri_porta_ospite"]) + (off_a - ht_shots_on[match_id]["tiri_fuori_ospite"]) >= 0  # Tiri totali ospite 2°T
                    and ht_shots_on[match_id]["attacchi_pericolosi_casa"] >= 30       # Attacchi pericolosi casa 1°T
                    and ht_shots_on[match_id]["attacchi_pericolosi_ospite"] >= 0      # Attacchi pericolosi ospite 1°T
                    and ht_shots_on[match_id]["tiri_porta_casa"] >= 2                 # Tiri in porta casa 1° tempo
                    and ht_shots_on[match_id]["tiri_porta_ospite"] >= 0               # Tiri in porta ospite 1° tempo
                    and ht_shots_on[match_id]["tiri_totali_casa"] >= 4                # Tiri totali casa 1° tempo
                    and ht_shots_on[match_id]["tiri_totali_ospite"] >= 0              # Tiri totali ospite 1° tempo
                    and off_h >= 0                   # tiri fuori casa
                    and tot_shots_h >= 0             # tiri totali casa
                    and isinstance(p_goal, list)
                    and len(p_goal) == 1
                    and max(float(x.strip()) for x in p_goal[0].split(",")) >= 3.5
                    and isinstance(p_asian, list)
                    and len(p_asian) == 1
                    and min(float(x.strip()) for x in p_asian[0].split(",")) <= -2.0
                ):
                    tiri_porta_2t = on_h - ht_shots_on[match_id]["tiri_porta_casa"]
                    tiri_porta_2t_ospite = on_a - ht_shots_on[match_id]["tiri_porta_ospite"]
                    tiri_fuori_2t = off_h - ht_shots_on[match_id]["tiri_fuori_casa"]
                    tiri_fuori_2t_ospite = off_a - ht_shots_on[match_id]["tiri_fuori_ospite"]
                    over_line = hg + ag + 0.5
                    msg = (
                        "⚽ GIOCA FAVORITA CASA PERDE\n\n"
                        f"✅ OVER {over_line:.1f} al Minuto 85\n"
                        "🔴 GIOCARE 25 💶\n\n"
                        f"Lega: {league}\n"
                        f"Partita: {home} vs {away}\n"
                        f"Ora inizio: {start}\n\n"
                        f"Minuto: {minute}' Secondo Tempo\n"
                        f"Handicap live: {handi_raw}\n\n"
                        f"Handicap iniziale: {p_asian}\n"
                        f"Gol line: {p_goal}\n"
                        f"Attacchi peric. live: {datt_h} - {datt_a}\n"
                        f"Attacchi pericolosi 2°T: {attacchi_pericolosi_casa_2t}-{attacchi_pericolosi_ospite_2t}\n"
                        f"Tiri in porta 2°T: {tiri_porta_2t}-{tiri_porta_2t_ospite}\n"
                        f"Tiri fuori 2°T: {tiri_fuori_2t}-{tiri_fuori_2t_ospite}\n"
                        f"Attacchi pericolosi 1°T: {ht_shots_on[match_id]['attacchi_pericolosi_casa']}-{ht_shots_on[match_id]['attacchi_pericolosi_ospite']}\n"
                        f"Tiri in porta 1°T: {ht_shots_on[match_id]['tiri_porta_casa']}-{ht_shots_on[match_id]['tiri_porta_ospite']}\n"
                        f"Tiri fuori 1°T: {ht_shots_on[match_id]['tiri_fuori_casa']}-{ht_shots_on[match_id]['tiri_fuori_ospite']}\n"
                        f"Tiri in porta live: {on_h} - {on_a}\n"
                        f"Tiri fuori live: {off_h} - {off_a}\n"
                        f"Risultato 1°T: {hf_hg}-{hf_ag}\n"
                        f"Risultato live: {hg} - {ag}\n\n"
                        f"✅ OVER {over_line:.1f} al Minuto 85\n"
                        "🔴 GIOCARE 25 💶\n"
                        "------------------------\n"
                        "🔵 QUOTA MINIMA → 1.40\n"
                    )
                    send_msg(msg)                    
                    state["r13"] = True

                # ================= ⚽ GIOCA REGOLA 20° PRIMO TEMPO =================
                # (come l’abbiamo testata prima, solo la favorita casa con handi -6..-1.0)
                if (
                    not state["r14"]                 # non ancora mandato
                    and not is_female_match(sex, home, away)   # solo maschi
                    and handi_val is not None
                    and -3.0 <= handi_val <= -1.5
                    and red_h == 0
                    and red_a == 0
                    and minute in [22]
                    and (hg, ag) in [
                        (1,0),(1,2),(1,1),(2,0),(3,0),(2,2),(3,1),
                        (2,1),(0,1),(4,0)
                    ]  
                    and datt_h >= 10                 # pericolosi casa
                    and on_h >= 6
                    and off_h >= 0
                    and tot_shots_h >= 6
                    and isinstance(p_goal, list)
                    and len(p_goal) == 1
                    and max(float(x.strip()) for x in p_goal[0].split(",")) >= 3.5
                    and isinstance(p_asian, list)
                    and len(p_asian) == 1
                    and min(float(x.strip()) for x in p_asian[0].split(",")) <= -2.0
                ):
                    over_line = hg + ag + 0.5
                    msg = (
                        "⚽️ GIOCA REGOLA 20° PRIMO TEMPO\n\n"
                        f"✅ OVER {over_line:.1f} PRIMO TEMPO\n"
                        "🔴 GIOCARE 5 💶\n\n"
                        f"Lega: {league}\n"
                        f"Partita: {home} vs {away}\n"
                        f"Ora inizio: {start}\n\n"
                        f"Minuto: {minute}' Primo Tempo\n"
                        f"Handicap live: {handi_raw}\n\n"
                        f"Handicap iniziale: {p_asian}\n"
                        f"Gol line: {p_goal}\n"
                        f"Attacchi peric. live: {datt_h} - {datt_a}\n"
                        f"Tiri in porta live: {on_h} - {on_a}\n"
                        f"Tiri fuori live: {off_h} - {off_a}\n"
                        f"Risultato 1°T: {hf_hg}-{hf_ag}\n"
                        f"Risultato live: {hg} - {ag}\n\n"
                        f"✅ OVER {over_line:.1f} PRIMO TEMPO\n"
                        "🔴 GIOCARE 5 💶\n"
                        "------------------------\n"
                        "🔵 QUOTA MINIMA → 1.40\n"
                    )
                    send_msg(msg)
                    state["r14"] = True

                # ================= ⚽ GIOCA FAST & FURIOUS =================
                # CONTROLLO RISULTATO SOLO REGOLA 5
                if match_id in ht_shots_on and not state["r15_result_changed"]:
                    if (
                        hg != ht_shots_on[match_id]["risultato_pt_casa"]
                        or ag != ht_shots_on[match_id]["risultato_pt_ospite"]
                    ):
                        state["r15_result_changed"] = True

                # CALCOLO ATTACCHI PERICOLOSI SECONDO TEMPO
                attacchi_pericolosi_casa_2t = 0
                attacchi_pericolosi_ospite_2t = 0

                if match_id in ht_shots_on:
                    base_dang_h = ht_shots_on[match_id]["attacchi_pericolosi_casa"]
                    base_dang_a = ht_shots_on[match_id]["attacchi_pericolosi_ospite"]

                    if base_dang_h is not None:
                        attacchi_pericolosi_casa_2t = datt_h - base_dang_h

                    if base_dang_a is not None:
                        attacchi_pericolosi_ospite_2t = datt_a - base_dang_a
                if (
                    not state["r15"]                 # non ancora mandato
                    and not state["r15_result_changed"]  # risultato non cambiato
                    and not is_female_match(sex, home, away)   # solo maschi
                    and handi_val is not None
                    and red_h == 0
                    and red_a == 0
                    and -2.5 <= handi_val <= -0.0
                    and ish == "1"
                    and 55 <= minute <= 60
                    and f"{hf_hg}-{hf_ag}" in (
                        "1-0",
                        "2-0",
                        "3-0",
                        "4-0",
                        "2-1",
                        "3-1",
                        "4-1",
                        "3-2",
                        "4-2",
                        "4-3"
                    )
                    and match_id in ht_shots_on
                    and attacchi_pericolosi_casa_2t >= 18                             # Attacchi pericolosi casa 2°T
                    and attacchi_pericolosi_ospite_2t >= 0                            # Attacchi pericolosi ospite 2°T             
                    and on_h >= ht_shots_on[match_id]["tiri_porta_casa"] + 2          # Tiri in porta casa 2° tempo
                    and on_a >= ht_shots_on[match_id]["tiri_porta_ospite"] + 0        # Tiri in porta ospite 2° tempo
                    and off_h >= ht_shots_on[match_id]["tiri_fuori_casa"] + 0         # Tiri fuori casa 2° tempo
                    and off_a >= ht_shots_on[match_id]["tiri_fuori_ospite"] + 0       # Tiri fuori ospite 2° tempo
                    and (on_h - ht_shots_on[match_id]["tiri_porta_casa"]) + (off_h - ht_shots_on[match_id]["tiri_fuori_casa"]) >= 4      # Tiri totali casa 2°T
                    and (on_a - ht_shots_on[match_id]["tiri_porta_ospite"]) + (off_a - ht_shots_on[match_id]["tiri_fuori_ospite"]) >= 0  # Tiri totali ospite 2°T
                    and ht_shots_on[match_id]["attacchi_pericolosi_casa"] >= 35       # Attacchi pericolosi casa 1°T
                    and ht_shots_on[match_id]["attacchi_pericolosi_ospite"] >= 0      # Attacchi pericolosi ospite 1°T
                    and ht_shots_on[match_id]["tiri_porta_casa"] >= 3                 # Tiri in porta casa 1° tempo
                    and ht_shots_on[match_id]["tiri_porta_ospite"] >= 0               # Tiri in porta ospite 1° tempo
                    and off_h >= 0                   # tiri fuori casa
                    and tot_shots_h >= 0             # tiri totali casa
                    and isinstance(p_goal, list)
                    and len(p_goal) == 1
                    and max(float(x.strip()) for x in p_goal[0].split(",")) >= 3.5
                    and isinstance(p_asian, list)
                    and len(p_asian) == 1
                    and min(float(x.strip()) for x in p_asian[0].split(",")) <= -2.0
                ):
                    tiri_porta_2t = on_h - ht_shots_on[match_id]["tiri_porta_casa"]
                    tiri_porta_2t_ospite = on_a - ht_shots_on[match_id]["tiri_porta_ospite"]
                    tiri_fuori_2t = off_h - ht_shots_on[match_id]["tiri_fuori_casa"]
                    tiri_fuori_2t_ospite = off_a - ht_shots_on[match_id]["tiri_fuori_ospite"]
                    over_line = hg + ag + 0.5
                    msg = (
                        "⚽ GIOCA FAST & FURIOUS\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f} al Minuto 85\n"
                        "🔴 GIOCARE 25 💶\n\n"
                        f"Lega: {league}\n"
                        f"Partita: {home} vs {away}\n"
                        f"Ora inizio: {start}\n\n"
                        f"Minuto: {minute}' Secondo Tempo\n"
                        f"Handicap live: {handi_raw}\n\n"
                        f"Handicap iniziale: {p_asian}\n"
                        f"Gol line: {p_goal}\n"
                        f"Attacchi pericolosi: {datt_h} - {datt_a}\n"
                        f"Attacchi pericolosi 2°T: {attacchi_pericolosi_casa_2t}-{attacchi_pericolosi_ospite_2t}\n"
                        f"Tiri in porta 2°T: {tiri_porta_2t}-{tiri_porta_2t_ospite}\n"
                        f"Tiri fuori 2°T: {tiri_fuori_2t}-{tiri_fuori_2t_ospite}\n"
                        f"Attacchi pericolosi 1°T: {ht_shots_on[match_id]['attacchi_pericolosi_casa']}-{ht_shots_on[match_id]['attacchi_pericolosi_ospite']}\n"
                        f"Tiri in porta 1°T: {ht_shots_on[match_id]['tiri_porta_casa']}-{ht_shots_on[match_id]['tiri_porta_ospite']}\n"
                        f"Tiri fuori 1°T: {ht_shots_on[match_id]['tiri_fuori_casa']}-{ht_shots_on[match_id]['tiri_fuori_ospite']}\n"
                        f"Tiri in porta live: {on_h} - {on_a}\n"
                        f"Tiri fuori live: {off_h} - {off_a}\n"
                        f"Risultato 1°T: {hf_hg}-{hf_ag}\n"
                        f"Risultato live: {hg} - {ag}\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f} al Minuto 85\n"
                        "🔴 GIOCARE 25 💶\n"
                        "------------------------\n"
                        "🔵 QUOTA MINIMA → 1.40\n"
                    )
                    send_msg(msg)                    
                    state["r15"] = True

                # ================= ⚽️ GIOCA REGOLA XG 2 GOL =================
                # Solo MASCHILI, handi casa +3.5..+1.5, minuto 60,
                # pericolosi casa >= 10, tiri totali >= 1
                if (
                    not state["r16"]                 # non ancora mandato
                    and not is_female_match(sex, home, away)   # solo maschi
                    and handi_val is not None
                    and xg_h is not None
                    and xg_a is not None
                    and float(xg_h) >= 1.30       # XG CASA
                    and float(xg_a) >= 1.30       # XG OSPITE 
                    and -3.5 <= handi_val <= -0.0
                    and red_h == 0
                    and red_a == 0
                    and ish == "0"
                    and minute in [44]
                    and (
                        f"{hf_hg}-{hf_ag}" == "0-1" or
                        f"{hf_hg}-{hf_ag}" == "1-1" or
                        f"{hf_hg}-{hf_ag}" == "1-2" or
                        f"{hf_hg}-{hf_ag}" == "2-2"
                    )
                    and datt_h >= 10
                    and on_h >= 0
                    and off_h >= 0                 # tiri fuori porta casa
                    and tot_shots_h >= 1
                    and isinstance(p_goal, list)
                    and len(p_goal) == 1
                    and max(float(x.strip()) for x in p_goal[0].split(",")) >= 3.5
                    and isinstance(p_asian, list)
                    and len(p_asian) == 1
                    and min(float(x.strip()) for x in p_asian[0].split(",")) <= -1.0
                ):
                    over_line = hg + ag + 1.5
                    msg = (
                        "⚽ GIOCA REGOLA XG 2 GOL\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n"
                        "🔴 GIOCARE 10 💶\n\n"
                        f"Lega: {league}\n"
                        f"Partita: {home} vs {away}\n"
                        f"Ora inizio: {start}\n\n"
                        f"Minuto: {minute}' Secondo Tempo\n"
                        f"Handicap live: {handi_raw}\n\n"
                        f"Handicap iniziale: {p_asian}\n"
                        f"Gol line: {p_goal}\n"
                        f"Attacchi peric. live: {datt_h} - {datt_a}\n"
                        f"Tiri in porta live: {on_h} - {on_a}\n"
                        f"Tiri fuori live: {off_h} - {off_a}\n"
                        f"Risultato 1°T: {hf_hg}-{hf_ag}\n"
                        f"Risultato live: {hg} - {ag}\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n"
                        "🔴 GIOCARE 10 💶\n"
                        "------------------------\n"
                        "🔵 QUOTA MINIMA → 1.40\n"
                    )
                    send_msg(msg)
                    state["r16"] = True

                # ================= ⚽️ GIOCA FAVORITA 8 TIRI =================
                # CONTROLLO RISULTATO SOLO REGOLA 5
                if match_id in ht_shots_on and not state["r17_result_changed"]:
                    if (
                        hg != ht_shots_on[match_id]["risultato_pt_casa"]
                        or ag != ht_shots_on[match_id]["risultato_pt_ospite"]
                    ):
                        state["r17_result_changed"] = True

                # CALCOLO ATTACCHI PERICOLOSI SECONDO TEMPO
                attacchi_pericolosi_casa_2t = 0
                attacchi_pericolosi_ospite_2t = 0

                if match_id in ht_shots_on:
                    base_dang_h = ht_shots_on[match_id]["attacchi_pericolosi_casa"]
                    base_dang_a = ht_shots_on[match_id]["attacchi_pericolosi_ospite"]

                    if base_dang_h is not None:
                        attacchi_pericolosi_casa_2t = datt_h - base_dang_h

                    if base_dang_a is not None:
                        attacchi_pericolosi_ospite_2t = datt_a - base_dang_a
                if (
                    not state["r17"]                 # non ancora mandato
                    and not state["r17_result_changed"]  # risultato non cambiato
                    and not is_female_match(sex, home, away)   # solo maschi
                    and handi_val is not None
                    and red_h == 0
                    and red_a == 0
                    and -2.5 <= handi_val <= -0.0
                    and ish == "1"
                    and 60 <= minute <= 70
                    and f"{hf_hg}-{hf_ag}" in (
                        "1-0",
                        "2-0",
                        "0-0",
                        "1-1",
                        "3-0",
                        "4-0",
                        "2-1",
                        "3-1",
                        "4-1",
                        "3-2",
                        "4-2",
                        "2-2"
                    )
                    and match_id in ht_shots_on
                    and attacchi_pericolosi_casa_2t >= 1                              # Attacchi pericolosi casa 2°T
                    and attacchi_pericolosi_ospite_2t >= 1                            # Attacchi pericolosi ospite 2°T
                    and on_h >= ht_shots_on[match_id]["tiri_porta_casa"] + 2          # Tiri in porta casa 2°T
                    and on_a >= ht_shots_on[match_id]["tiri_porta_ospite"] + 0        # Tiri in porta ospite 2°T
                    and off_h >= ht_shots_on[match_id]["tiri_fuori_casa"] + 2         # Tiri in porta casa 2°T
                    and off_a >= ht_shots_on[match_id]["tiri_fuori_ospite"] + 0       # Tiri fuori ospite 2°T
                    and ht_shots_on[match_id]["attacchi_pericolosi_casa"] >= 25       # Attacchi pericolosi casa 1°T
                    and ht_shots_on[match_id]["attacchi_pericolosi_ospite"] >= 0      # Attacchi pericolosi ospite 1°T
                    and ht_shots_on[match_id]["tiri_porta_casa"] >= 3                 # Tiri in porta casa 1° tempo
                    and ht_shots_on[match_id]["tiri_porta_ospite"] >= 2               # Tiri in porta ospite 1° tempo
                    and datt_h >= 40                 # Attacchi pericolosi live
                    and (on_h + on_a) >= 13          # tiri in porta casa e ospite live
                    and on_h >= 8                    # tiri in porta casa live
                    and on_a >= 4                    # tiri in porta ospite live
                    and off_h >= 0                   # tiri fuori casa live
                    and tot_shots_h >= 0             # tiri totali casa live
                    and isinstance(p_goal, list)
                    and len(p_goal) == 1
                    and max(float(x.strip()) for x in p_goal[0].split(",")) >= 3.5
                    and isinstance(p_asian, list)
                    and len(p_asian) == 1
                    and min(float(x.strip()) for x in p_asian[0].split(",")) <= -2.0
                ):
                    tiri_porta_2t = on_h - ht_shots_on[match_id]["tiri_porta_casa"]
                    tiri_porta_2t_ospite = on_a - ht_shots_on[match_id]["tiri_porta_ospite"]
                    tiri_fuori_2t = off_h - ht_shots_on[match_id]["tiri_fuori_casa"]
                    tiri_fuori_2t_ospite = off_a - ht_shots_on[match_id]["tiri_fuori_ospite"]
                    over_line = hg + ag + 0.5
                    msg = (
                        "⚽ GIOCA FAVORITA 8 TIRI\n\n"
                        f"✅ OVER {over_line:.1f} al Minuto 85\n"
                        "🔴 GIOCARE 5 💶\n\n"
                        f"Lega: {league}\n"
                        f"Partita: {home} vs {away}\n"
                        f"Ora inizio: {start}\n\n"
                        f"Minuto: {minute}' Secondo Tempo\n"
                        f"Handicap live: {handi_raw}\n\n"
                        f"Handicap iniziale: {p_asian}\n"
                        f"Gol line: {p_goal}\n"
                        f"Attacchi peric. live: {datt_h} - {datt_a}\n"
                        f"Attacchi pericolosi 2°T: {attacchi_pericolosi_casa_2t}-{attacchi_pericolosi_ospite_2t}\n"
                        f"Tiri in porta 2°T: {tiri_porta_2t}-{tiri_porta_2t_ospite}\n"
                        f"Tiri fuori 2°T: {tiri_fuori_2t}-{tiri_fuori_2t_ospite}\n"
                        f"Attacchi pericolosi 1°T: {ht_shots_on[match_id]['attacchi_pericolosi_casa']}-{ht_shots_on[match_id]['attacchi_pericolosi_ospite']}\n"
                        f"Tiri in porta 1°T: {ht_shots_on[match_id]['tiri_porta_casa']}-{ht_shots_on[match_id]['tiri_porta_ospite']}\n"
                        f"Tiri fuori 1°T: {ht_shots_on[match_id]['tiri_fuori_casa']}-{ht_shots_on[match_id]['tiri_fuori_ospite']}\n"
                        f"Tiri in porta live: {on_h} - {on_a}\n"
                        f"Tiri fuori live: {off_h} - {off_a}\n"
                        f"Risultato 1°T: {hf_hg}-{hf_ag}\n"
                        f"Risultato live: {hg} - {ag}\n\n"
                        f"✅ OVER {over_line:.1f} al Minuto 85\n"
                        "🔴 GIOCARE 5 💶\n"
                        "------------------------\n"
                        "🔵 QUOTA MINIMA → 1.40\n"
                    )
                    send_msg(msg)                    
                    state["r17"] = True

                # =============== ⚽️ FAST & FURIOUS CASA ===============
                # Solo MASCHILI, casa -1.0..-2.5, minuto 59,
                # risultati ammessi, pericolosi >= 0,
                # tiri in porta >= 0, tiri totali >= 0
                if (
                    not state["r18"]                      # non ancora mandato
                    and not is_female_match(sex, home, away)   # solo maschi
                    and handi_val is not None
                    and -3.5 <= handi_val <= -0.0
                    and red_h == 0
                    and red_a == 0
                    and minute in [44]
                    and (hg, ag) in [
                        (1,0),(2,0),(3,0),(4,0),(2,1),(3,1),(3,2),(4,2),(4,3)
                    ]  
                    and datt_h >= 99
                    and on_h >= 4
                    and off_h >= 0
                    and tot_shots_h >= 0
                    and isinstance(p_goal, list)
                    and len(p_goal) == 1
                    and max(float(x.strip()) for x in p_goal[0].split(",")) >= 3.5
                    and isinstance(p_asian, list)
                    and len(p_asian) == 1
                    and min(float(x.strip()) for x in p_asian[0].split(",")) <= -2.0
                ):
                    over_line = hg + ag + 0.5
                    msg = (
                        "⚽ FAST & FURIOUS CASA\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n\n"
                        f"Lega: {league}\n"
                        f"Partita: {home} vs {away}\n"
                        f"Ora inizio: {start}\n\n"
                        f"Minuto: {minute}'\n"
                        f"Handicap live: {handi_raw}\n\n"
                        f"Handicap iniziale: {p_asian}\n"
                        f"Gol line: {p_goal}\n"
                        f"Attacchi pericolosi: {datt_h} - {datt_a}\n"
                        f"Tiri in porta: {on_h} - {on_a}\n"
                        f"Tiri fuori: {off_h} - {off_a}\n"
                        f"Risultato 1°T: {hf_hg}-{hf_ag}\n"
                        f"Risultato attuale: {hg} - {ag}\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n"
                        "------------------------\n"
                        "🔵 QUOTA MINIMA → 1.40\n"
                    )
                    send_msg(msg)
                    state["r18"] = True

            # =============== ⚽️  GIOCA FAVORITA 8 TIRI AL 70° ===============
                # Solo MASCHILI, casa -1.0..-2.5, minuto 59,
                # risultati ammessi, pericolosi >= 0,
                # tiri in porta >= 0, tiri totali >= 0
                if (
                    not state["r19"]                      # non ancora mandato
                    and not is_female_match(sex, home, away)   # solo maschi
                    and handi_val is not None
                    and -3.0 <= handi_val <= -0.0
                    and red_h == 0
                    and red_a == 0
                    and minute in [70]
                    and ish == "1"
                    and (
                        (
                            f"{hf_hg}-{hf_ag}" == "1-0"
                            and (hg, ag) == (1,0)
                        )
                        or
                        (
                            f"{hf_hg}-{hf_ag}" == "2-0"
                            and (hg, ag) == (2,0)
                        )
                        or
                        (
                            f"{hf_hg}-{hf_ag}" == "3-0"
                            and (hg, ag) == (3,0)
                        )
                        or
                        (
                            f"{hf_hg}-{hf_ag}" == "4-0"
                            and (hg, ag) == (4,0)
                        )
                        or
                        (
                            f"{hf_hg}-{hf_ag}" == "2-1"
                            and (hg, ag) == (2,1)
                        )
                        or
                        (
                            f"{hf_hg}-{hf_ag}" == "3-1"
                            and (hg, ag) == (3,1)
                        )
                        or
                        (
                            f"{hf_hg}-{hf_ag}" == "4-1"
                            and (hg, ag) == (4,1)
                        )
                        or
                        (
                            f"{hf_hg}-{hf_ag}" == "4-2"
                            and (hg, ag) == (4,2)
                        )
                        or
                        (
                            f"{hf_hg}-{hf_ag}" == "3-2"
                            and (hg, ag) == (3,2)
                        )
                    )
                    and datt_h >= 99
                    and (on_h + on_a) >= 13        # tiri in porta casa e ospite
                    and on_h >= 8 
                    and on_a >= 4           
                    and off_h >= 0
                    and tot_shots_h >= 0
                    and isinstance(p_goal, list)
                    and len(p_goal) == 1
                    and max(float(x.strip()) for x in p_goal[0].split(",")) >= 3.5
                    and isinstance(p_asian, list)
                    and len(p_asian) == 1
                    and min(float(x.strip()) for x in p_asian[0].split(",")) <= -2.0
                ):
                    over_line = hg + ag + 0.5
                    msg = (
                        "⚽️ GIOCA FAVORITA 8 TIRI AL 70°\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n\n"
                        f"Lega: {league}\n"
                        f"Partita: {home} vs {away}\n"
                        f"Ora inizio: {start}\n\n"
                        f"Minuto: {minute}'\n"
                        f"Handicap live: {handi_raw}\n\n"
                        f"Handicap iniziale: {p_asian}\n"
                        f"Gol line: {p_goal}\n"
                        f"Attacchi pericolosi: {datt_h} - {datt_a}\n"
                        f"Tiri in porta: {on_h} - {on_a}\n"
                        f"Tiri fuori: {off_h} - {off_a}\n"
                        f"Risultato attuale: {hg} - {ag}\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n"
                        "------------------------\n"
                        "🔵 QUOTA MINIMA → 1.40\n"
                    )
                    send_msg(msg)
                    state["r19"] = True

                        # =============== ⚽ PAREGGIO PRIMO TEMPO ===============
                # Solo MASCHILI, casa -1.0..-2.5, minuto 59,
                # risultati ammessi, pericolosi >= 0,
                # tiri in porta >= 0, tiri totali >= 0
                if (
                    not state["r20"]                      # non ancora mandato
                    and not is_female_match(sex, home, away)   # solo maschi
                    and handi_val is not None
                    and red_h == 0
                    and red_a == 0
                    and -1.5 <= handi_val <= +0.5
                    and ish == "0"
                    and minute in [44]
                    and (hg, ag) in [
                        (0,0),(1,1),(1,0),(0,1),(1,2),(2,1)
                    ]    
                    and datt_h >= 99                 # attacchi pericolosi casa
                    and (                     
                        (on_h >= 3 and on_a >= 2)        # Tiri in porta
                        or
                        (on_h >= 2 and on_a >= 3)        # Tiri in porta
                    )  
                    and off_h >= 0                   # tiri fuori casa
                    and tot_shots_h >= 0             # tiri totali casa
                    and isinstance(p_goal, list)
                    and len(p_goal) == 1
                    and max(float(x.strip()) for x in p_goal[0].split(",")) >= 3.0
                    and isinstance(p_asian, list)
                    and len(p_asian) == 1
                    and -1.0 <= min(float(x.strip()) for x in p_asian[0].split(",")) <= +0.5
                ):
                    over_line = hg + ag + 0.5
                    msg = (
                        "⚽ PAREGGIO PRIMO TEMPO\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n\n"
                        f"Lega: {league}\n"
                        f"Partita: {home} vs {away}\n"
                        f"Ora inizio: {start}\n\n"
                        f"Minuto: {minute}'\n"
                        f"Handicap live: {handi_raw}\n\n"
                        f"Handicap iniziale: {p_asian}\n"
                        f"Gol line: {p_goal}\n"
                        f"Attacchi pericolosi: {datt_h} - {datt_a}\n"
                        f"Tiri in porta: {on_h} - {on_a}\n"
                        f"Tiri fuori: {off_h} - {off_a}\n"
                        f"Risultato 1°T: {hf_hg}-{hf_ag}\n"
                        f"Risultato attuale: {hg} - {ag}\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n"
                        "------------------------\n"
                        "🔵 QUOTA MINIMA → 1.40\n"
                    )
                    send_msg(msg)
                    state["r20"] = True

                # =============== ⚽️  FAVORITA 8 TIRI AL 70° ===============
                # Solo MASCHILI, casa -1.0..-2.5, minuto 59,
                # risultati ammessi, pericolosi >= 0,
                # tiri in porta >= 0, tiri totali >= 0
                if (
                    not state["r21"]                      # non ancora mandato
                    and not is_female_match(sex, home, away)   # solo maschi
                    and handi_val is not None
                    and -3.0 <= handi_val <= -0.0
                    and red_h == 0
                    and red_a == 0
                    and minute in [70]
                    and ish == "1"
                    and (
                        f"{hf_hg}-{hf_ag}" == "2-0" or
                        f"{hf_hg}-{hf_ag}" == "9-9"
                    )
                    and (hg, ag) in [
                        (2,0)
                    ]  
                    and datt_h >= 99
                    and (on_h + on_a) >= 12        # tiri in porta casa e ospite
                    and on_h >= 8 
                    and on_a >= 3           
                    and off_h >= 0
                    and tot_shots_h >= 0
                    and isinstance(p_goal, list)
                    and len(p_goal) == 1
                    and max(float(x.strip()) for x in p_goal[0].split(",")) >= 3.5
                    and isinstance(p_asian, list)
                    and len(p_asian) == 1
                    and min(float(x.strip()) for x in p_asian[0].split(",")) <= -2.0
                ):
                    over_line = hg + ag + 0.5
                    msg = (
                        "⚽️ FAVORITA 8 TIRI AL 70°\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n\n"
                        f"Lega: {league}\n"
                        f"Partita: {home} vs {away}\n"
                        f"Ora inizio: {start}\n\n"
                        f"Minuto: {minute}'\n"
                        f"Handicap live: {handi_raw}\n\n"
                        f"Handicap iniziale: {p_asian}\n"
                        f"Gol line: {p_goal}\n"
                        f"ESPULSIONI: {red_h} - {red_a}\n"
                        f"Attacchi pericolosi: {datt_h} - {datt_a}\n"
                        f"Tiri in porta: {on_h} - {on_a}\n"
                        f"Tiri fuori: {off_h} - {off_a}\n"
                        f"Risultato 1°T: {hf_hg}-{hf_ag}\n"
                        f"Risultato attuale: {hg} - {ag}\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n"
                        "------------------------\n"
                        "🔵 QUOTA MINIMA → 1.40\n"
                    )
                    send_msg(msg)
                    state["r21"] = True

                # ================= ⚽ GIOCA FAVORITA PAREGGIA AL 75° =================
                # CONTROLLO RISULTATO SOLO REGOLA 5
                if match_id in ht_shots_on and not state["r22_result_changed"]:
                    if (
                        hg != ht_shots_on[match_id]["risultato_pt_casa"]
                        or ag != ht_shots_on[match_id]["risultato_pt_ospite"]
                    ):
                        state["r22_result_changed"] = True

                # CALCOLO ATTACCHI PERICOLOSI SECONDO TEMPO
                attacchi_pericolosi_casa_2t = 0
                attacchi_pericolosi_ospite_2t = 0

                if match_id in ht_shots_on:
                    base_dang_h = ht_shots_on[match_id]["attacchi_pericolosi_casa"]
                    base_dang_a = ht_shots_on[match_id]["attacchi_pericolosi_ospite"]

                    if base_dang_h is not None:
                        attacchi_pericolosi_casa_2t = datt_h - base_dang_h

                    if base_dang_a is not None:
                        attacchi_pericolosi_ospite_2t = datt_a - base_dang_a
                if (
                    not state["r22"]                 # non ancora mandato
                    and not state["r22_result_changed"]  # risultato non cambiato
                    and not is_female_match(sex, home, away)   # solo maschi
                    and handi_val is not None
                    and red_h == 0
                    and red_a == 0
                    and -2.5 <= handi_val <= -0.0
                    and ish == "1"
                    and minute in [52]
                    and f"{hf_hg}-{hf_ag}" in (
                        "0-0",
                        "2-2",
                        "1-1"
                    )
                    and match_id in ht_shots_on
                    and attacchi_pericolosi_casa_2t >= 5                           # Attacchi pericolosi casa 2°T
                    and attacchi_pericolosi_ospite_2t >= 0                          # Attacchi pericolosi ospite 2°T
                    and on_h >= ht_shots_on[match_id]["tiri_porta_casa"] + 1        # Tiri in porta casa 2°T
                    and on_a >= ht_shots_on[match_id]["tiri_porta_ospite"] + 0      # Tiri in porta ospite 2°T
                    and off_h >= ht_shots_on[match_id]["tiri_fuori_casa"] + 0       # Tiri fuori casa 2°T
                    and off_a >= ht_shots_on[match_id]["tiri_fuori_ospite"] + 0     # Tiri fuori ospite 2°T
                    and (on_h - ht_shots_on[match_id]["tiri_porta_casa"]) + (off_h - ht_shots_on[match_id]["tiri_fuori_casa"]) >= 2      # Tiri totali casa 2°T
                    and (on_a - ht_shots_on[match_id]["tiri_porta_ospite"]) + (off_a - ht_shots_on[match_id]["tiri_fuori_ospite"]) >= 0  # Tiri totali ospite 2°T
                    and ht_shots_on[match_id]["attacchi_pericolosi_casa"] >= 30     # Attacchi pericolosi casa 1°T
                    and ht_shots_on[match_id]["attacchi_pericolosi_ospite"] >= 0    # Attacchi pericolosi ospite 1°T
                    and ht_shots_on[match_id]["tiri_porta_casa"] >= 4               # Tiri in porta casa 1°T
                    and ht_shots_on[match_id]["tiri_porta_ospite"] >= 0             # Tiri in porta ospite 1°T
                    and ht_shots_on[match_id]["tiri_totali_casa"] >= 7              # Tiri totali casa 1°T
                    and ht_shots_on[match_id]["tiri_totali_ospite"] >= 0            # Tiri totali ospite 1°T
                    and off_h >= 0                   # tiri fuori casa live
                    and tot_shots_h >= 0             # tiri totali casa live
                    and isinstance(p_goal, list)
                    and len(p_goal) == 1
                    and max(float(x.strip()) for x in p_goal[0].split(",")) >= 3.5
                    and isinstance(p_asian, list)
                    and len(p_asian) == 1
                    and min(float(x.strip()) for x in p_asian[0].split(",")) <= -2.0
                ):
                    tiri_porta_2t = on_h - ht_shots_on[match_id]["tiri_porta_casa"]
                    tiri_porta_2t_ospite = on_a - ht_shots_on[match_id]["tiri_porta_ospite"]
                    tiri_fuori_2t = off_h - ht_shots_on[match_id]["tiri_fuori_casa"]
                    tiri_fuori_2t_ospite = off_a - ht_shots_on[match_id]["tiri_fuori_ospite"]
                    over_line = hg + ag + 0.5
                    msg = (
                        "⚽ GIOCA FAVORITA PAREGGIA AL 75\n\n"
                        f"✅ OVER {over_line:.1f} al Minuto 75\n"
                        "🔴 GIOCARE 5 💶\n\n"
                        f"Lega: {league}\n"
                        f"Partita: {home} vs {away}\n"
                        f"Ora inizio: {start}\n\n"
                        f"Minuto: {minute}' Secondo Tempo\n"
                        f"Handicap live: {handi_raw}\n\n"
                        f"Handicap iniziale: {p_asian}\n"
                        f"Gol line: {p_goal}\n"
                        f"Attacchi peric. live: {datt_h} - {datt_a}\n"
                        f"Attacchi pericolosi 2°T: {attacchi_pericolosi_casa_2t}-{attacchi_pericolosi_ospite_2t}\n"
                        f"Tiri in porta 2°T: {tiri_porta_2t}-{tiri_porta_2t_ospite}\n"
                        f"Tiri fuori 2°T: {tiri_fuori_2t}-{tiri_fuori_2t_ospite}\n"
                        f"Tiri totali 2°T: {(on_h - ht_shots_on[match_id]['tiri_porta_casa']) + (off_h - ht_shots_on[match_id]['tiri_fuori_casa'])}-{(on_a - ht_shots_on[match_id]['tiri_porta_ospite']) + (off_a - ht_shots_on[match_id]['tiri_fuori_ospite'])}\n"
                        f"Attacchi pericolosi 1°T: {ht_shots_on[match_id]['attacchi_pericolosi_casa']}-{ht_shots_on[match_id]['attacchi_pericolosi_ospite']}\n"
                        f"Tiri in porta 1°T: {ht_shots_on[match_id]['tiri_porta_casa']}-{ht_shots_on[match_id]['tiri_porta_ospite']}\n"
                        f"Tiri fuori 1°T: {ht_shots_on[match_id]['tiri_fuori_casa']}-{ht_shots_on[match_id]['tiri_fuori_ospite']}\n"
                        f"Tiri in porta live: {on_h} - {on_a}\n"
                        f"Tiri fuori live: {off_h} - {off_a}\n"
                        f"Risultato 1°T: {hf_hg}-{hf_ag}\n"
                        f"Risultato live: {hg} - {ag}\n\n"
                        f"✅ OVER {over_line:.1f} al Minuto 75\n"
                        "🔴 GIOCARE 5 💶\n"
                        "------------------------\n"
                        "🔵 QUOTA MINIMA → 1.40\n"
                    )
                    send_msg(msg)                    
                    state["r22"] = True

                # =============== ⚽️ GIOCARE IMMEDIATAMENTE XG OSPITE ===============
                # Solo MASCHILI, casa -1.0..-2.5, minuto 59,
                # risultati ammessi, pericolosi >= 0,
                # tiri in porta >= 0, tiri totali >= 0
                if (
                    not state["r23"]                      # non ancora mandato
                    and "Lech" in home                    
                    and not is_female_match(sex, home, away)   # solo maschi
                    and handi_val is not None
                    and xg_h is not None
                    and xg_a is not None
                    and float(xg_h) >= 0.00       # XG CASA
                    and float(xg_a) >= 0.80       # XG OSPITE
                    and +0.0 <= handi_val <= +4.0
                    and red_h == 0
                    and red_a == 0
                    and minute in [59]
                    and (hg, ag) in [
                        (1,2)
                    ]    
                    and datt_h >= 99
                    and on_h >= 0
                    and off_h >= 0
                    and tot_shots_h >= 0
                ):
                    over_line = hg + ag + 0.5
                    msg = (
                        "⚽️ GIOCARE IMMEDIATAMENTE XG OSPITE\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n\n"
                        f"Lega: {league}\n"
                        f"Partita: {home} vs {away}\n"
                        f"Ora inizio: {start}\n\n"
                        f"Minuto: {minute}'\n"
                        f"Handicap live: {handi_raw}\n\n"
                        f"XG: {xg_h}-{xg_a}\n"
                        f"Handicap iniziale: {p_asian}\n"
                        f"Gol line: {p_goal}\n"
                        f"ESPULSIONI: {red_h} - {red_a}\n"
                        f"Attacchi pericolosi: {datt_h} - {datt_a}\n"
                        f"Tiri in porta: {on_h} - {on_a}\n"
                        f"Tiri fuori: {off_h} - {off_a}\n"
                        f"Risultato 1°T: {hf_hg}-{hf_ag}\n"
                        f"Risultato attuale: {hg} - {ag}\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n"
                        "------------------------\n"
                        "🔵 QUOTA MINIMA → 1.40\n"
                    )
                    send_msg(msg)
                    state["r23"] = True

                # =============== 1-GIOCARE IMMEDIATAMENTE GOL ENTRO 59° ===============
                # Solo MASCHILI, casa -1.0..-2.5, minuto 59,
                # risultati ammessi, pericolosi >= 0,
                # tiri in porta >= 0, tiri totali >= 0
                if (
                    not state["r24"]                      # non ancora mandato
                    and "Al-Kharitiyath" in home                    
                    and not is_female_match(sex, home, away)   # solo maschi
                    and handi_val is not None
                    and red_h == 0
                    and red_a == 0
                    and -4.0 <= handi_val <= -0.0
                    and minute in [59]
                    and (hg, ag) in [
                        (1,0)
                    ]    
                    and datt_h >= 99
                    and on_h >= 3
                    and off_h >= 0
                    and tot_shots_h >= 1
                ):
                    over_line = hg + ag + 0.5
                    msg = (
                        "⚽️ GIOCA IMMEDIATAMENTE GOL ENTRO 59°\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n\n"
                        f"Lega: {league}\n"
                        f"Partita: {home} vs {away}\n"
                        f"Ora inizio: {start}\n\n"
                        f"Minuto: {minute}'\n"
                        f"Handicap live: {handi_raw}\n\n"
                        f"Handicap iniziale: {p_asian}\n"
                        f"Gol line: {p_goal}\n"
                        f"Attacchi pericolosi: {datt_h} - {datt_a}\n"
                        f"Tiri in porta: {on_h} - {on_a}\n"
                        f"Tiri fuori: {off_h} - {off_a}\n"
                        f"Risultato 1°T: {hf_hg}-{hf_ag}\n"
                        f"Risultato attuale: {hg} - {ag}\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n"
                        "------------------------\n"
                        "🔵 QUOTA MINIMA → 1.40\n"
                    )
                    send_msg(msg)
                    state["r24"] = True

                       # ================= ⚽ GIOCA PAREGGIO PRIMO TEMPO =================
                # CONTROLLO RISULTATO SOLO REGOLA 5
                if match_id in ht_shots_on and not state["r25_result_changed"]:
                    if (
                        hg != ht_shots_on[match_id]["risultato_pt_casa"]
                        or ag != ht_shots_on[match_id]["risultato_pt_ospite"]
                    ):
                        state["r25_result_changed"] = True
                if (
                    not state["r25"]                 # non ancora mandato
                    and not state["r25_result_changed"]  # risultato non cambiato
                    and not is_female_match(sex, home, away)   # solo maschi
                    and handi_val is not None
                    and red_h == 0
                    and red_a == 0
                    and -1.0 <= handi_val <= +1.0
                    and ish == "1"
                    and 55 <= minute <= 60
                    and f"{hf_hg}-{hf_ag}" in (
                        "0-1",
                        "1-0",
                        "1-1",
                        "1-2",
                        "2-1"
                    )
                    and datt_h >= 0                 # attacchi pericolosi casa
                    and match_id in ht_shots_on
                    and on_h >= ht_shots_on[match_id]["tiri_porta_casa"] + 2      # Tiri in porta casa 2°T
                    and on_a >= ht_shots_on[match_id]["tiri_porta_ospite"] + 1    # Tiri in porta ospite 2°T
                    and off_h >= ht_shots_on[match_id]["tiri_fuori_casa"] + 0     # Tiri fuori casa 2°T
                    and off_a >= ht_shots_on[match_id]["tiri_fuori_ospite"] + 0   # Tiri fuori ospite 2°T
                    and (on_h - ht_shots_on[match_id]["tiri_porta_casa"]) + (off_h - ht_shots_on[match_id]["tiri_fuori_casa"]) >= 3      # Tiri totali casa 2°T
                    and (on_a - ht_shots_on[match_id]["tiri_porta_ospite"]) + (off_a - ht_shots_on[match_id]["tiri_fuori_ospite"]) >= 3  # Tiri totali ospite 2°T
                    and ht_shots_on[match_id]["tiri_porta_casa"] >= 2             # Tiri in porta casa 1°T
                    and ht_shots_on[match_id]["tiri_porta_ospite"] >= 2           # Tiri in porta ospite 1°T
                    and off_h >= 0                   # tiri fuori casa
                    and tot_shots_h >= 0             # tiri totali casa
                    and isinstance(p_goal, list)
                    and len(p_goal) == 1
                    and max(float(x.strip()) for x in p_goal[0].split(",")) >= 3.0
                    and isinstance(p_asian, list)
                    and len(p_asian) == 1
                    and -1.0 <= min(float(x.strip()) for x in p_asian[0].split(",")) <= +1.0
                ):
                    tiri_porta_2t = on_h - ht_shots_on[match_id]["tiri_porta_casa"]
                    tiri_porta_2t_ospite = on_a - ht_shots_on[match_id]["tiri_porta_ospite"]
                    tiri_fuori_2t = off_h - ht_shots_on[match_id]["tiri_fuori_casa"]
                    tiri_fuori_2t_ospite = off_a - ht_shots_on[match_id]["tiri_fuori_ospite"]
                    over_line = hg + ag + 0.5
                    msg = (
                        "⚽ GIOCA PAREGGIO PRIMO TEMPO\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n"
                        "🔴 GIOCARE 10 💶\n\n"
                        f"Lega: {league}\n"
                        f"Partita: {home} vs {away}\n"
                        f"Ora inizio: {start}\n\n"
                        f"Minuto: {minute}' Secondo Tempo\n"
                        f"Handicap live: {handi_raw}\n\n"
                        f"Handicap iniziale: {p_asian}\n"
                        f"Gol line: {p_goal}\n"
                        f"Attacchi peric. live: {datt_h} - {datt_a}\n"
                        f"Tiri in porta 2°T: {tiri_porta_2t}-{tiri_porta_2t_ospite}\n"
                        f"Tiri fuori 2°T: {tiri_fuori_2t}-{tiri_fuori_2t_ospite}\n"
                        f"Tiri in porta live: {on_h} - {on_a}\n"
                        f"Tiri fuori live: {off_h} - {off_a}\n"
                        f"Risultato 1°T: {hf_hg}-{hf_ag}\n"
                        f"Risultato live: {hg} - {ag}\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n"
                        "🔴 GIOCARE 10 💶\n"
                        "------------------------\n"
                        "🔵 QUOTA MINIMA → 1.40\n"
                    )
                    send_msg(msg)                    
                    state["r25"] = True

           # ================= ⚽ GIOCA PAREGGIO PRIMO TEMPO =================
                # CONTROLLO RISULTATO SOLO REGOLA 5
                if match_id in ht_shots_on and not state["r26_result_changed"]:
                    if (
                        hg != ht_shots_on[match_id]["risultato_pt_casa"]
                        or ag != ht_shots_on[match_id]["risultato_pt_ospite"]
                    ):
                        state["r26_result_changed"] = True
                if (
                    not state["r26"]                 # non ancora mandato
                    and not state["r26_result_changed"]  # risultato non cambiato
                    and not is_female_match(sex, home, away)   # solo maschi
                    and handi_val is not None
                    and red_h == 0
                    and red_a == 0
                    and -1.0 <= handi_val <= +1.0
                    and ish == "1"
                    and 55 <= minute <= 60
                    and f"{hf_hg}-{hf_ag}" in (
                        "0-1",
                        "1-0",
                        "1-1",
                        "1-2",
                        "2-1"
                    )
                    and datt_h >= 99                                              # attacchi pericolosi casa
                    and match_id in ht_shots_on
                    and on_h >= ht_shots_on[match_id]["tiri_porta_casa"] + 2      # Tiri in porta casa 2°T
                    and on_a >= ht_shots_on[match_id]["tiri_porta_ospite"] + 1    # Tiri in porta ospite 2°T
                    and off_h >= ht_shots_on[match_id]["tiri_fuori_casa"] + 0     # Tiri fuori casa 2°T
                    and off_a >= ht_shots_on[match_id]["tiri_fuori_ospite"] + 0   # Tiri fuori ospite 2°T
                    and (on_h - ht_shots_on[match_id]["tiri_porta_casa"]) + (off_h - ht_shots_on[match_id]["tiri_fuori_casa"]) >= 3      # Tiri totali casa 2°T
                    and (on_a - ht_shots_on[match_id]["tiri_porta_ospite"]) + (off_a - ht_shots_on[match_id]["tiri_fuori_ospite"]) >= 3  # Tiri totali ospite 2°T
                    and ht_shots_on[match_id]["tiri_porta_casa"] >= 2             # Tiri in porta casa 1°T
                    and ht_shots_on[match_id]["tiri_porta_ospite"] >= 2           # Tiri in porta ospite 1°T
                    and off_h >= 0                   # tiri fuori casa
                    and tot_shots_h >= 0             # tiri totali casa
                    and isinstance(p_goal, list)
                    and len(p_goal) == 1
                    and max(float(x.strip()) for x in p_goal[0].split(",")) >= 3.0
                    and isinstance(p_asian, list)
                    and len(p_asian) == 1
                    and -1.0 <= min(float(x.strip()) for x in p_asian[0].split(",")) <= +1.0
                ):
                    tiri_porta_2t = on_h - ht_shots_on[match_id]["tiri_porta_casa"]
                    tiri_porta_2t_ospite = on_a - ht_shots_on[match_id]["tiri_porta_ospite"]
                    tiri_fuori_2t = off_h - ht_shots_on[match_id]["tiri_fuori_casa"]
                    tiri_fuori_2t_ospite = off_a - ht_shots_on[match_id]["tiri_fuori_ospite"]
                    over_line = hg + ag + 0.5
                    msg = (
                        "⚽ GIOCA PAREGGIO PRIMO TEMPO\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n"
                        "🔴 GIOCARE 10 💶\n\n"
                        f"Lega: {league}\n"
                        f"Partita: {home} vs {away}\n"
                        f"Ora inizio: {start}\n\n"
                        f"Minuto: {minute}' Secondo Tempo\n"
                        f"Handicap live: {handi_raw}\n\n"
                        f"Handicap iniziale: {p_asian}\n"
                        f"Gol line: {p_goal}\n"
                        f"Attacchi peric. live: {datt_h} - {datt_a}\n"
                        f"Tiri in porta 2°T: {tiri_porta_2t}-{tiri_porta_2t_ospite}\n"
                        f"Tiri fuori 2°T: {tiri_fuori_2t}-{tiri_fuori_2t_ospite}\n"
                        f"Tiri in porta live: {on_h} - {on_a}\n"
                        f"Tiri fuori live: {off_h} - {off_a}\n"
                        f"Risultato 1°T: {hf_hg}-{hf_ag}\n"
                        f"Risultato live: {hg} - {ag}\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n"
                        "🔴 GIOCARE 10 💶\n"
                        "------------------------\n"
                        "🔵 QUOTA MINIMA → 1.40\n"
                    )
                    send_msg(msg)                    
                    state["r26"] = True

            # =============== ⚽️ GIOCA FAVORITA 1-0 1°T ===============
                # Solo MASCHILI, casa -1.0..-2.5, minuto 59,
                # risultati ammessi, pericolosi >= 0,
                # tiri in porta >= 0, tiri totali >= 0
                if (
                    not state["r27"]                      # non ancora mandato
                    and not is_female_match(sex, home, away)   # solo maschi
                    and handi_val is not None
                    and red_h == 0
                    and red_a == 0
                    and -4.0 <= handi_val <= -0.5
                    and minute in [44]
                    and (hg, ag) in [
                        (1,0)
                    ]    
                    and datt_h >= 30
                    and on_h >= 6
                    and off_h >= 0
                    and tot_shots_h >= 9
                    and isinstance(p_goal, list)
                    and len(p_goal) == 1
                    and max(float(x.strip()) for x in p_goal[0].split(",")) >= 3.5
                    and isinstance(p_asian, list)
                    and len(p_asian) == 1
                    and min(float(x.strip()) for x in p_asian[0].split(",")) <= -2.0
                ):
                    over_line = hg + ag + 1.5
                    msg = (
                        "⚽️ GIOCA FAVORITA 1-0 1°T\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n"
                        "🔴 GIOCARE 5 💶\n\n"
                        f"Lega: {league}\n"
                        f"Partita: {home} vs {away}\n"
                        f"Ora inizio: {start}\n\n"
                        f"Minuto: {minute}' Primo Tempo\n"
                        f"Handicap live: {handi_raw}\n\n"
                        f"Handicap iniziale: {p_asian}\n"
                        f"Gol line: {p_goal}\n"
                        f"Attacchi peric. live: {datt_h} - {datt_a}\n"
                        f"Tiri in porta live: {on_h} - {on_a}\n"
                        f"Tiri fuori live: {off_h} - {off_a}\n"
                        f"Risultato 1°T: {hf_hg}-{hf_ag}\n"
                        f"Risultato live: {hg} - {ag}\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n"
                        "🔴 GIOCARE 5 💶\n"
                        "------------------------\n"
                        "🔵 QUOTA MINIMA → 1.40\n"
                    )
                    send_msg(msg)
                    state["r27"] = True

            # ================= ⚽ GIOCA PAREGGIO PRIMO TEMPO =================
                # CONTROLLO RISULTATO SOLO REGOLA 5
                if match_id in ht_shots_on and not state["r28_result_changed"]:
                    if (
                        hg != ht_shots_on[match_id]["risultato_pt_casa"]
                        or ag != ht_shots_on[match_id]["risultato_pt_ospite"]
                    ):
                        state["r28_result_changed"] = True
                if (
                    not state["r28"]                 # non ancora mandato
                    and not state["r28_result_changed"]  # risultato non cambiato
                    and not is_female_match(sex, home, away)   # solo maschi
                    and handi_val is not None
                    and red_h == 0
                    and red_a == 0
                    and -1.0 <= handi_val <= +1.0
                    and ish == "1"
                    and 55 <= minute <= 60
                    and f"{hf_hg}-{hf_ag}" in (
                        "0-0",
                        "9-9"
                    )
                    and datt_h >= 0                 # attacchi pericolosi casa
                    and match_id in ht_shots_on
                    and on_h >= ht_shots_on[match_id]["tiri_porta_casa"] + 1      # Tiri in porta casa 2°T
                    and on_a >= ht_shots_on[match_id]["tiri_porta_ospite"] + 2    # Tiri in porta ospite 2°T
                    and off_h >= ht_shots_on[match_id]["tiri_fuori_casa"] + 0     # Tiri fuori casa 2°T
                    and off_a >= ht_shots_on[match_id]["tiri_fuori_ospite"] + 0   # Tiri fuori ospite 2°T
                    and (on_h - ht_shots_on[match_id]["tiri_porta_casa"]) + (off_h - ht_shots_on[match_id]["tiri_fuori_casa"]) >= 3      # Tiri totali casa 2°T
                    and (on_a - ht_shots_on[match_id]["tiri_porta_ospite"]) + (off_a - ht_shots_on[match_id]["tiri_fuori_ospite"]) >= 3  # Tiri totali ospite 2°T
                    and ht_shots_on[match_id]["tiri_porta_casa"] >= 2             # Tiri in porta casa 1°T
                    and ht_shots_on[match_id]["tiri_porta_ospite"] >= 2           # Tiri in porta ospite 1°T
                    and off_h >= 0                   # tiri fuori casa
                    and tot_shots_h >= 0             # tiri totali casa
                    and isinstance(p_goal, list)
                    and len(p_goal) == 1
                    and max(float(x.strip()) for x in p_goal[0].split(",")) >= 3.0
                    and isinstance(p_asian, list)
                    and len(p_asian) == 1
                    and -1.0 <= min(float(x.strip()) for x in p_asian[0].split(",")) <= +1.0
                ):
                    tiri_porta_2t = on_h - ht_shots_on[match_id]["tiri_porta_casa"]
                    tiri_porta_2t_ospite = on_a - ht_shots_on[match_id]["tiri_porta_ospite"]
                    tiri_fuori_2t = off_h - ht_shots_on[match_id]["tiri_fuori_casa"]
                    tiri_fuori_2t_ospite = off_a - ht_shots_on[match_id]["tiri_fuori_ospite"]
                    over_line = hg + ag + 0.5
                    msg = (
                        "⚽ GIOCA PAREGGIO PRIMO TEMPO\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n"
                        "🔴 GIOCARE 10 💶\n\n"
                        f"Lega: {league}\n"
                        f"Partita: {home} vs {away}\n"
                        f"Ora inizio: {start}\n\n"
                        f"Minuto: {minute}' Secondo Tempo\n"
                        f"Handicap live: {handi_raw}\n\n"
                        f"Handicap iniziale: {p_asian}\n"
                        f"Gol line: {p_goal}\n"
                        f"Attacchi peric. live: {datt_h} - {datt_a}\n"
                        f"Tiri in porta 2°T: {tiri_porta_2t}-{tiri_porta_2t_ospite}\n"
                        f"Tiri fuori 2°T: {tiri_fuori_2t}-{tiri_fuori_2t_ospite}\n"
                        f"Tiri in porta live: {on_h} - {on_a}\n"
                        f"Tiri fuori live: {off_h} - {off_a}\n"
                        f"Risultato 1°T: {hf_hg}-{hf_ag}\n"
                        f"Risultato live: {hg} - {ag}\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n"
                        "🔴 GIOCARE 10 💶\n"
                        "------------------------\n"
                        "🔵 QUOTA MINIMA → 1.40\n"
                    )
                    send_msg(msg)                    
                    state["r28"] = True

            # ================= ⚽ GIOCA PAREGGIO PRIMO TEMPO =================
                # CONTROLLO RISULTATO SOLO REGOLA 5
                if match_id in ht_shots_on and not state["r29_result_changed"]:
                    if (
                        hg != ht_shots_on[match_id]["risultato_pt_casa"]
                        or ag != ht_shots_on[match_id]["risultato_pt_ospite"]
                    ):
                        state["r29_result_changed"] = True
                if (
                    not state["r29"]                 # non ancora mandato
                    and not state["r29_result_changed"]  # risultato non cambiato
                    and not is_female_match(sex, home, away)   # solo maschi
                    and handi_val is not None
                    and red_h == 0
                    and red_a == 0
                    and -1.0 <= handi_val <= +1.0
                    and ish == "1"
                    and 55 <= minute <= 60
                    and f"{hf_hg}-{hf_ag}" in (
                        "0-0",
                        "9-9"
                    )
                    and datt_h >= 0                 # attacchi pericolosi casa
                    and match_id in ht_shots_on
                    and on_h >= ht_shots_on[match_id]["tiri_porta_casa"] + 2      # Tiri in porta casa 2°T
                    and on_a >= ht_shots_on[match_id]["tiri_porta_ospite"] + 1    # Tiri in porta ospite 2°T
                    and off_h >= ht_shots_on[match_id]["tiri_fuori_casa"] + 0     # Tiri fuori casa 2°T
                    and off_a >= ht_shots_on[match_id]["tiri_fuori_ospite"] + 0   # Tiri fuori ospite 2°T
                    and (on_h - ht_shots_on[match_id]["tiri_porta_casa"]) + (off_h - ht_shots_on[match_id]["tiri_fuori_casa"]) >= 3      # Tiri totali casa 2°T
                    and (on_a - ht_shots_on[match_id]["tiri_porta_ospite"]) + (off_a - ht_shots_on[match_id]["tiri_fuori_ospite"]) >= 3  # Tiri totali ospite 2°T
                    and ht_shots_on[match_id]["tiri_porta_casa"] >= 2             # Tiri in porta casa 1°T
                    and ht_shots_on[match_id]["tiri_porta_ospite"] >= 2           # Tiri in porta ospite 1°T
                    and datt_h >= 0
                    and tot_shots_h >= 0
                    and tot_shots_h >= 0
                    and isinstance(p_goal, list)
                    and len(p_goal) == 1
                    and max(float(x.strip()) for x in p_goal[0].split(",")) >= 3.0
                    and isinstance(p_asian, list)
                    and len(p_asian) == 1
                    and -1.0 <= min(float(x.strip()) for x in p_asian[0].split(",")) <= +1.0
                ):
                    tiri_porta_2t = on_h - ht_shots_on[match_id]["tiri_porta_casa"]
                    tiri_porta_2t_ospite = on_a - ht_shots_on[match_id]["tiri_porta_ospite"]
                    tiri_fuori_2t = off_h - ht_shots_on[match_id]["tiri_fuori_casa"]
                    tiri_fuori_2t_ospite = off_a - ht_shots_on[match_id]["tiri_fuori_ospite"]
                    over_line = hg + ag + 0.5
                    msg = (
                        "⚽ GIOCA PAREGGIO PRIMO TEMPO\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n"
                        "🔴 GIOCARE 10 💶\n\n"
                        f"Lega: {league}\n"
                        f"Partita: {home} vs {away}\n"
                        f"Ora inizio: {start}\n\n"
                        f"Minuto: {minute}' Secondo Tempo\n"
                        f"Handicap live: {handi_raw}\n\n"
                        f"Handicap iniziale: {p_asian}\n"
                        f"Gol line: {p_goal}\n"
                        f"Attacchi peric. live: {datt_h} - {datt_a}\n"
                        f"Tiri in porta 2°T: {tiri_porta_2t}-{tiri_porta_2t_ospite}\n"
                        f"Tiri fuori 2°T: {tiri_fuori_2t}-{tiri_fuori_2t_ospite}\n"
                        f"Tiri in porta live: {on_h} - {on_a}\n"
                        f"Tiri fuori live: {off_h} - {off_a}\n"
                        f"Risultato 1°T: {hf_hg}-{hf_ag}\n"
                        f"Risultato live: {hg} - {ag}\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n"
                        "🔴 GIOCARE 10 💶\n"
                        "------------------------\n"
                        "🔵 QUOTA MINIMA → 1.40\n"
                    )
                    send_msg(msg)                    
                    state["r29"] = True

            # =============== ⚽️ DA GIOCARE METODO TIRI IN PORTA 1 ===============
                # Solo MASCHILI, casa -1.0..-2.5, minuto 59,
                # risultati ammessi, pericolosi >= 0,
                # tiri in porta >= 0, tiri totali >= 0
                if (
                    not state["r30"]                      # non ancora mandato
                    and (
                        (
                            "Tung" in home                  # 1° SQUADRA
                            and ish == "1"
                            and 50 <= minute <= 60         # Minuto
                            and (hg, ag) == (0,0)          # Risultato
                            and datt_h >= 99                # Attacchi pericolosi
                            and (
                                (on_h >= 6 and on_a >= 3)   # Tiri in porta
                                or
                                (on_h >= 5 and on_a >= 4)
                            )
                            and (
                                (off_h >= 5 and off_a >= 7)  # Tiri fuori 
                                or
                                (off_h >= 4 and off_a >= 8)  # Tiri fuori 
                            )
                            and tot_shots_h >= 0             # Tiri totali casa
                        )
                        or
                        (
                            "Wisla" in home                 # 2° SQUADRA
                            and ish == "1"
                            and 50 <= minute <= 60              # Minuto
                            and (hg, ag) == (0,0)           # Risultato
                            and datt_h >= 99                 # Attacchi pericolosi
                            and (
                                (on_h >= 7 and on_a >= 3)    # Tiri in porta
                                or
                                (on_h >= 6 and on_a >= 4)
                            )
                            and (
                                (off_h >= 5 and off_a >= 3)  # Tiri fuori 
                                or
                                (off_h >= 4 and off_a >= 4)  # Tiri fuori 
                            )
                            and tot_shots_h >= 0             # Tiri totali casa
                        )
                        or
                        (
                            "Fanatico" in home                  # 3° SQUADRA
                            and ish == "1"
                            and 50 <= minute <= 60                # Minuto
                            and (hg, ag) == (1,0)             # Risultato
                            and datt_h >= 99                   # Attacchi pericolosi
                            and (
                                (on_h >= 3 and on_a >= 2)      # Tiri in porta
                                or
                                (on_h >= 5 and on_a >= 4)
                            ) 
                            and (
                                (off_h >= 4 and off_a >= 0)  # Tiri fuori 
                                or
                                (off_h >= 22 and off_a >= 22)  # Tiri fuori 
                            )
                            and tot_shots_h >= 0             # Tiri totali casa
                        )
                        or
                        (
                            "Montpellier" in home                    # 4° SQUADRA
                            and ish == "1"
                            and 50 <= minute <= 60                 # Minuto
                            and (hg, ag) == (2,1)              # Risultato
                            and datt_h >= 99                    # Attacchi pericolosi
                            and (
                                (on_h >= 5 and on_a >= 3)       # Tiri in porta
                                or
                                (on_h >= 4 and on_a >= 4)
                            ) 
                            and (
                                (off_h >= 3 and off_a >= 3)  # Tiri fuori 
                                or
                                (off_h >= 22 and off_a >= 22)  # Tiri fuori 
                            )
                            and tot_shots_h >= 0             # Tiri totali casa
                        )
                        or
                        (
                            "Redcar" in home                  # 5° SQUADRA
                            and ish == "1"
                            and 50 <= minute <= 60                  # Minuto
                            and (hg, ag) == (1,0)               # Risultato
                            and datt_h >= 99                     # Attacchi pericolosi
                            and (                     
                                (on_h >= 5 and on_a >= 6)        # Tiri in porta
                                or
                                (on_h >= 4 and on_a >= 7)
                            ) 
                            and (
                                (off_h >= 5 and off_a >= 6)  # Tiri fuori 
                                or
                                (off_h >= 22 and off_a >= 22)  # Tiri fuori 
                            )
                            and tot_shots_h >= 0             # Tiri totali casa
                        )
                        or
                        (
                            "Colchester" in home                  # 6° SQUADRA
                            and ish == "1"
                            and 50 <= minute <= 60                  # Minuto
                            and (hg, ag) == (2,1)               # Risultato
                            and datt_h >= 99                     # Attacchi pericolosi
                            and (                     
                                (on_h >= 5 and on_a >= 5)        # Tiri in porta
                                or
                                (on_h >= 4 and on_a >= 6)
                            )  
                            and (
                                (off_h >= 3 and off_a >= 6)  # Tiri fuori 
                                or
                                (off_h >= 22 and off_a >= 22)  # Tiri fuori 
                            )
                            and tot_shots_h >= 0             # Tiri totali casa
                        )
                    )                    
                    and not is_female_match(sex, home, away)   # solo maschi
                    and handi_val is not None
                    and red_h == 0
                    and red_a == 0
                    and -4.0 <= handi_val <= +0.5
                ):
                    over_line = hg + ag + 0.5
                    msg = (
                        "DA GIOCARE METODO TIRI IN PORTA\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n\n"
                        f"Lega: {league}\n"
                        f"Partita: {home} vs {away}\n"
                        f"Ora inizio: {start}\n\n"
                        f"Minuto: {minute}'\n"
                        f"Handicap live: {handi_raw}\n\n"
                        f"Handicap iniziale: {p_asian}\n"
                        f"Gol line: {p_goal}\n"
                        f"Attacchi pericolosi: {datt_h} - {datt_a}\n"
                        f"Tiri in porta: {on_h} - {on_a}\n"
                        f"Tiri fuori: {off_h} - {off_a}\n"
                        f"Risultato 1°T: {hf_hg}-{hf_ag}\n"
                        f"Risultato attuale: {hg} - {ag}\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n"
                        "------------------------\n"
                        "🔵 QUOTA MINIMA → 1.40\n"
                    )
                    send_msg(msg)
                    state["r30"] = True

            # =============== ⚽️ DA GIOCARE METODO TIRI IN PORTA 2 ===============
                # Solo MASCHILI, casa -1.0..-2.5, minuto 59,
                # risultati ammessi, pericolosi >= 0,
                # tiri in porta >= 0, tiri totali >= 0
                if (
                    not state["r31"]                      # non ancora mandato
                    and (
                        (
                            "Nice" in home                  # 7° SQUADRA
                            and ish == "1"
                            and 50 <= minute <= 60             # Minuto
                            and (hg, ag) == (2,1)          # Risultato
                            and datt_h >= 99                # Attacchi pericolosi
                            and (
                                (on_h >= 6 and on_a >= 3)   # Tiri in porta
                                or
                                (on_h >= 5 and on_a >= 4)
                            )
                            and (
                                (off_h >= 9 and off_a >= 6)  # Tiri fuori 
                                or
                                (off_h >= 8 and off_a >= 7)  # Tiri fuori 
                            )
                            and tot_shots_h >= 0             # Tiri totali casa
                        )
                        or
                        (
                            "Charleroi" in home                 # 8° SQUADRA
                            and ish == "1"
                            and 50 <= minute <= 60              # Minuto
                            and (hg, ag) == (0,0)           # Risultato
                            and datt_h >= 99                 # Attacchi pericolosi
                            and (
                                (on_h >= 6 and on_a >= 3)    # Tiri in porta
                                or
                                (on_h >= 5 and on_a >= 4)
                            )
                            and (
                                (off_h >= 7 and off_a >= 3)  # Tiri fuori 
                                or
                                (off_h >= 6 and off_a >= 4)  # Tiri fuori 
                            )
                            and tot_shots_h >= 0             # Tiri totali casa
                        )
                        or
                        (
                            "Leamington" in home                  # 9° SQUADRA
                            and ish == "1"
                            and 50 <= minute <= 60                # Minuto
                            and (hg, ag) == (1,2)             # Risultato
                            and datt_h >= 99                   # Attacchi pericolosi
                            and (
                                (on_h >= 5 and on_a >= 7)      # Tiri in porta
                                or
                                (on_h >= 4 and on_a >= 8)
                            ) 
                            and (
                                (off_h >= 3 and off_a >= 5)  # Tiri fuori 
                                or
                                (off_h >= 22 and off_a >= 22)  # Tiri fuori 
                            )
                            and tot_shots_h >= 0             # Tiri totali casa
                        )
                        or
                        (
                            "Louletano" in home                    # 10° SQUADRA
                            and ish == "1"
                            and 50 <= minute <= 60                 # Minuto
                            and (hg, ag) == (2,1)              # Risultato
                            and datt_h >= 99                    # Attacchi pericolosi
                            and (
                                (on_h >= 6 and on_a >= 3)       # Tiri in porta
                                or
                                (on_h >= 5 and on_a >= 4)
                            ) 
                            and (
                                (off_h >= 3 and off_a >= 5)  # Tiri fuori 
                                or
                                (off_h >= 22 and off_a >= 22)  # Tiri fuori 
                            )
                            and tot_shots_h >= 0             # Tiri totali casa
                        )
                        or
                        (
                            "Swindon" in home                  # 11° SQUADRA
                            and ish == "1"
                            and 50 <= minute <= 60                  # Minuto
                            and (hg, ag) == (0,1)               # Risultato
                            and datt_h >= 99                     # Attacchi pericolosi
                            and (                     
                                (on_h >= 4 and on_a >= 4)        # Tiri in porta
                                or
                                (on_h >= 3 and on_a >= 5)
                            ) 
                            and (
                                (off_h >= 8 and off_a >= 4)  # Tiri fuori 
                                or
                                (off_h >= 22 and off_a >= 22)  # Tiri fuori 
                            )
                            and tot_shots_h >= 0             # Tiri totali casa
                        )
                        or
                        (
                            "Taipei" in home                  # 12° SQUADRA
                            and ish == "1"
                            and 50 <= minute <= 60                  # Minuto
                            and (hg, ag) == (1,1)               # Risultato
                            and datt_h >= 99                     # Attacchi pericolosi
                            and (                     
                                (on_h >= 4 and on_a >= 6)        # Tiri in porta
                                or
                                (on_h >= 3 and on_a >= 7)
                            )  
                            and (
                                (off_h >= 5 and off_a >= 3)  # Tiri fuori 
                                or
                                (off_h >= 22 and off_a >= 22)  # Tiri fuori 
                            )
                            and tot_shots_h >= 0             # Tiri totali casa
                        )
                    )                    
                    and not is_female_match(sex, home, away)   # solo maschi
                    and handi_val is not None
                    and red_h == 0
                    and red_a == 0
                    and -4.0 <= handi_val <= +0.5
                ):
                    over_line = hg + ag + 0.5
                    msg = (
                        "DA GIOCARE METODO TIRI IN PORTA\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n\n"
                        f"Lega: {league}\n"
                        f"Partita: {home} vs {away}\n"
                        f"Ora inizio: {start}\n\n"
                        f"Minuto: {minute}'\n"
                        f"Handicap live: {handi_raw}\n\n"
                        f"Handicap iniziale: {p_asian}\n"
                        f"Gol line: {p_goal}\n"
                        f"Attacchi pericolosi: {datt_h} - {datt_a}\n"
                        f"Tiri in porta: {on_h} - {on_a}\n"
                        f"Tiri fuori: {off_h} - {off_a}\n"
                        f"Risultato 1°T: {hf_hg}-{hf_ag}\n"
                        f"Risultato attuale: {hg} - {ag}\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n"
                        "------------------------\n"
                        "🔵 QUOTA MINIMA → 1.40\n"
                    )
                    send_msg(msg)
                    state["r31"] = True

                # =============== ⚽️ DA GIOCARE PROVA TIRI IN PORTA 1 ===============
                # Solo MASCHILI, casa -1.0..-2.5, minuto 59,
                # risultati ammessi, pericolosi >= 0,
                # tiri in porta >= 0, tiri totali >= 0
                if (
                    not state["r32"]                      # non ancora mandato
                    and (
                        (
                            "Stuttgart" in home                  # 1° SQUADRA
                            and ish == "1"
                            and 50 <= minute <= 60             # Minuto
                            and (hg, ag) in [              # Risultato
                                (1,2),(2,1)
                            ]    
                            and datt_h >= 99                # Attacchi pericolosi
                            and (
                                (on_h >= 4 and on_a >= 6)   # Tiri in porta
                                or
                                (on_h >= 22 and on_a >= 22)
                            )
                            and (
                                (off_h >= 6 and off_a >= 10)  # Tiri fuori 
                                or
                                (off_h >= 22 and off_a >= 22)  # Tiri fuori 
                            )
                            and tot_shots_h >= 0             # Tiri totali casa
                        )
                        or
                        (
                            "Ipswich" in home                 # 2° SQUADRA
                            and ish == "1"
                            and 50 <= minute <= 60              # Minuto
                            and (hg, ag) in [               # Risultato
                                (0,0),(2,2)
                            ]              
                            and datt_h >= 99                 # Attacchi pericolosi
                            and (
                                (on_h >= 4 and on_a >= 7)    # Tiri in porta
                                or
                                (on_h >= 22 and on_a >= 22)
                            )
                            and (
                                (off_h >= 6 and off_a >= 9)  # Tiri fuori 
                                or
                                (off_h >= 22 and off_a >= 22)  # Tiri fuori 
                            )
                            and tot_shots_h >= 0             # Tiri totali casa
                        )
                        or
                        (
                            "Trethomas" in home                  # 3° SQUADRA
                            and ish == "1"
                            and 50 <= minute <= 60                # Minuto
                            and (hg, ag) in [              # Risultato
                                (1,1),(0,0)
                            ]    
                            and datt_h >= 99                   # Attacchi pericolosi
                            and (
                                (on_h >= 5 and on_a >= 4)      # Tiri in porta
                                or
                                (on_h >= 22 and on_a >= 22)
                            ) 
                            and (
                                (off_h >= 12 and off_a >= 8)  # Tiri fuori 
                                or
                                (off_h >= 22 and off_a >= 22)  # Tiri fuori                             
                            )
                            and tot_shots_h >= 0             # Tiri totali casa
                        )
                        or
                        (
                            "Rapid" in home                    # 4° SQUADRA
                            and ish == "1"
                            and 50 <= minute <= 60                 # Minuto
                            and (hg, ag) in [              # Risultato
                                (1,1),(1,0)
                            ]    
                            and datt_h >= 99                    # Attacchi pericolosi
                            and (
                                (on_h >= 5 and on_a >= 4)       # Tiri in porta
                                or
                                (on_h >= 22 and on_a >= 22)
                            ) 
                            and (
                                (off_h >= 5 and off_a >= 5)  # Tiri fuori 
                                or
                                (off_h >= 22 and off_a >= 22)  # Tiri fuori 
                            )
                            and tot_shots_h >= 0             # Tiri totali casa
                        )
                        or
                        (
                            "Samsunspor" in home                  # 5° SQUADRA
                            and ish == "1"
                            and 50 <= minute <= 60              # Minuto
                            and (hg, ag) in [               # Risultato
                                (0,0),(1,1)
                            ]    
                            and datt_h >= 99                     # Attacchi pericolosi
                            and (                     
                                (on_h >= 11 and on_a >= 5)        # Tiri in porta
                                or
                                (on_h >= 22 and on_a >= 22)
                            ) 
                            and (
                                (off_h >= 10 and off_a >= 8)    # Tiri fuori 
                                or
                                (off_h >= 22 and off_a >= 22)  # Tiri fuori 
                            )
                            and tot_shots_h >= 0               # Tiri totali casa
                        )
                        or
                        (
                            "Gornik" in home                  # 6° SQUADRA
                            and ish == "1"
                            and 50 <= minute <= 60                  # Minuto
                            and (hg, ag) in [                   # Risultato
                                (0,1),(1,0)
                            ]    
                            and datt_h >= 99                     # Attacchi pericolosi
                            and (                     
                                (on_h >= 6 and on_a >= 4)       # Tiri in porta
                                or
                                (on_h >= 22 and on_a >= 22)
                            )  
                            and (
                                (off_h >= 6 and off_a >= 4)  # Tiri fuori 
                                or
                                (off_h >= 22 and off_a >= 22)  # Tiri fuori 
                            )
                            and tot_shots_h >= 0             # Tiri totali casa
                        )
                    )                    
                    and not is_female_match(sex, home, away)   # solo maschi
                    and handi_val is not None
                    and red_h == 0
                    and red_a == 0
                    and -4.0 <= handi_val <= +0.5
                ):
                    over_line = hg + ag + 0.5
                    msg = (
                        "DA GIOCARE PROVA TIRI IN PORTA\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n\n"
                        f"Lega: {league}\n"
                        f"Partita: {home} vs {away}\n"
                        f"Ora inizio: {start}\n\n"
                        f"Minuto: {minute}'\n"
                        f"Handicap live: {handi_raw}\n\n"
                        f"Handicap iniziale: {p_asian}\n"
                        f"Gol line: {p_goal}\n"
                        f"Attacchi pericolosi: {datt_h} - {datt_a}\n"
                        f"Tiri in porta: {on_h} - {on_a}\n"
                        f"Tiri fuori: {off_h} - {off_a}\n"
                        f"Risultato 1°T: {hf_hg}-{hf_ag}\n"
                        f"Risultato attuale: {hg} - {ag}\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n"
                        "------------------------\n"
                        "🔵 QUOTA MINIMA → 1.40\n"
                    )
                    send_msg(msg)
                    state["r32"] = True

                # ================= ⚽ GIOCA TIRI IN PORTA AL 70° 6+6 =================
                # CONTROLLO RISULTATO SOLO REGOLA 5
                if match_id in ht_shots_on and not state["r33_result_changed"]:
                    if (
                        hg != ht_shots_on[match_id]["risultato_pt_casa"]
                        or ag != ht_shots_on[match_id]["risultato_pt_ospite"]
                    ):
                        state["r33_result_changed"] = True
                if (
                    not state["r33"]                 # non ancora mandato
                    and not state["r33_result_changed"]  # risultato non cambiato
                    and not is_female_match(sex, home, away)   # solo maschi
                    and handi_val is not None
                    and red_h == 0
                    and red_a == 0
                    and -1.0 <= handi_val <= +1.0
                    and ish == "1"
                    and 65 <= minute <= 70
                    and f"{hf_hg}-{hf_ag}" in (
                        "0-1",
                        "1-0",
                        "1-2",
                        "2-1"
                    )
                    and datt_h >= 0                 # attacchi pericolosi casa
                    and match_id in ht_shots_on
                    and on_h >= ht_shots_on[match_id]["tiri_porta_casa"] + 1      # Tiri in porta casa 2°T
                    and on_a >= ht_shots_on[match_id]["tiri_porta_ospite"] + 1    # Tiri in porta ospite 2°T
                    and off_h >= ht_shots_on[match_id]["tiri_fuori_casa"] + 1     # Tiri fuori casa 2°T
                    and off_a >= ht_shots_on[match_id]["tiri_fuori_ospite"] + 1   # Tiri fuori ospite 2°T
                    and ht_shots_on[match_id]["tiri_porta_casa"] >= 2             # Tiri in porta casa 1°T
                    and ht_shots_on[match_id]["tiri_porta_ospite"] >= 2           # Tiri in porta ospite 1°T
                    and on_h >= 6
                    and off_h >= 6                 # tiri fuori porta casa
                    and on_a >= 5
                    and off_a >= 5                 # tiri fuori porta casa
                    and tot_shots_h >= 0
                    and isinstance(p_goal, list)
                    and len(p_goal) == 1
                    and max(float(x.strip()) for x in p_goal[0].split(",")) >= 3.0
                    and isinstance(p_asian, list)
                    and len(p_asian) == 1
                    and -1.0 <= min(float(x.strip()) for x in p_asian[0].split(",")) <= +1.0
                ):
                    tiri_porta_2t = on_h - ht_shots_on[match_id]["tiri_porta_casa"]
                    tiri_porta_2t_ospite = on_a - ht_shots_on[match_id]["tiri_porta_ospite"]
                    tiri_fuori_2t = off_h - ht_shots_on[match_id]["tiri_fuori_casa"]
                    tiri_fuori_2t_ospite = off_a - ht_shots_on[match_id]["tiri_fuori_ospite"]
                    over_line = hg + ag + 0.5
                    msg = (
                        "⚽ GIOCA TIRI IN PORTA AL 70° 6+6\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n"
                        "🔴 GIOCARE 1 💶\n\n"
                        f"Lega: {league}\n"
                        f"Partita: {home} vs {away}\n"
                        f"Ora inizio: {start}\n\n"
                        f"Minuto: {minute}' Secondo Tempo\n"
                        f"Handicap live: {handi_raw}\n\n"
                        f"Handicap iniziale: {p_asian}\n"
                        f"Gol line: {p_goal}\n"
                        f"Attacchi peric. live: {datt_h} - {datt_a}\n"
                        f"Tiri in porta 2°T: {tiri_porta_2t}-{tiri_porta_2t_ospite}\n"
                        f"Tiri fuori 2°T: {tiri_fuori_2t}-{tiri_fuori_2t_ospite}\n"
                        f"Tiri in porta live: {on_h} - {on_a}\n"
                        f"Tiri fuori live: {off_h} - {off_a}\n"
                        f"Risultato 1°T: {hf_hg}-{hf_ag}\n"
                        f"Risultato live: {hg} - {ag}\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n"
                        "🔴 GIOCARE 1 💶\n"
                        "------------------------\n"
                        "🔵 QUOTA MINIMA → 1.40\n"
                    )
                    send_msg(msg)
                    state["r33"] = True

                   # =============== ⚽️ ESPULSIONE OSPITE ENTRO IL 15° ===============
                # Solo MASCHILI, casa -1.0..-2.5, minuto 59,
                # risultati ammessi, pericolosi >= 0,
                # tiri in porta >= 0, tiri totali >= 0
                if (
                    not state["r34"]                      # non ancora mandato
                    and not is_female_match(sex, home, away)   # solo maschi
                    and handi_val is not None
                    and -3.5 <= handi_val <= -0.5
                    and red_h == 0
                    and red_a == 1
                    and 1 <= minute <= 15
                    and (hg, ag) in [
                        (0,0),(1,1),(1,0),(0,1),(2,0),(3,0),(2,1)
                    ]  
                    and datt_h >= 0
                    and on_h >= 0
                    and off_h >= 0                 # tiri fuori porta casa
                    and tot_shots_h >= 0
                    and isinstance(p_goal, list)
                    and len(p_goal) == 1
                    and max(float(x.strip()) for x in p_goal[0].split(",")) >= 3.5
                    and isinstance(p_asian, list)
                    and len(p_asian) == 1
                    and min(float(x.strip()) for x in p_asian[0].split(",")) <= -2.0
                ):
                    over_line = hg + ag + 2.5
                    msg = (
                        "⚽️ GIOCA ESPULSIONE OSPITE ENTRO IL 15°\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n"
                        "🔴 GIOCARE 1 💶\n\n"
                        f"Lega: {league}\n"
                        f"Partita: {home} vs {away}\n"
                        f"Ora inizio: {start}\n\n"
                        f"Minuto: {minute}' Primo Tempo\n"
                        f"Handicap live: {handi_raw}\n\n"
                        f"Handicap iniziale: {p_asian}\n"\
                        f"Gol line: {p_goal}\n"
                        f"Attacchi peric. live: {datt_h} - {datt_a}\n"
                        f"Tiri in porta live: {on_h} - {on_a}\n"
                        f"Tiri fuori live: {off_h} - {off_a}\n"
                        f"Risultato 1°T: {hf_hg}-{hf_ag}\n"
                        f"Risultato live : {hg} - {ag}\n\n"
                        f"✅ GIOCARE OVER {over_line:.1f}\n"
                        "🔴 GIOCARE 1 💶\n"
                        "------------------------\n"
                        "🔵 QUOTA MINIMA → 1.40\n"
                    )
                    send_msg(msg)
                    state["r34"] = True

            except Exception as e:
                print("Errore:", e)
                
        time.sleep(POLL_INTERVAL_SECONDS)


if __name__ == "__main__":
    main()
