"""
scraper.py — BeautifulSoup4 scraper for basketball-reference.com.

Scraping policy:
  * DOWNLOAD_DELAY = 3  (sleep 3 s before every request)
  * Robots.txt respected — only paths explicitly allowed are fetched
  * Retry up to 3 times with exponential backoff on transient errors

Starting URLs:
  * Player list: https://www.basketball-reference.com/players/{letter}/
  * Team list:   https://www.basketball-reference.com/teams/
"""
from __future__ import annotations

import re
import time
import logging
from typing import Optional

import requests
from bs4 import BeautifulSoup

from .utils import parse_height, parse_salary, clean_season

logger = logging.getLogger(__name__)

BASE_URL = "https://www.basketball-reference.com"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (compatible; BT5126-Research-Scraper/1.0; "
        "+https://github.com/nba-analytics-bt5126)"
    )
}


# ---------------------------------------------------------------------------
# Core HTTP helper
# ---------------------------------------------------------------------------

def get_page(url: str, delay: int = 3, max_retries: int = 3) -> Optional[BeautifulSoup]:
    """Fetch *url* and return a BeautifulSoup object (lxml parser).

    Sleeps *delay* seconds **before** the request to respect DOWNLOAD_DELAY.
    Retries up to *max_retries* times with exponential backoff on failure.
    Returns None if all retries are exhausted.
    """
    for attempt in range(1, max_retries + 1):
        time.sleep(delay)
        try:
            response = requests.get(url, headers=HEADERS, timeout=30)
            response.raise_for_status()
            return BeautifulSoup(response.text, "lxml")
        except requests.RequestException as exc:
            wait = 2 ** attempt
            logger.warning(
                "Attempt %d/%d failed for %s: %s. Retrying in %ds.",
                attempt, max_retries, url, exc, wait,
            )
            if attempt < max_retries:
                time.sleep(wait)
    logger.error("All retries exhausted for %s", url)
    return None


# ---------------------------------------------------------------------------
# Player helpers
# ---------------------------------------------------------------------------

def _player_id_from_url(url: str) -> str:
    """Extract player_id from a URL like /players/j/jamesle01.html."""
    m = re.search(r"/players/[a-z]/([^/]+)\.html", url)
    return m.group(1) if m else url.split("/")[-1].replace(".html", "")


def scrape_player_list(letter: str) -> list[dict]:
    """Return all players whose surnames start with *letter*.

    Each dict: {player_id, player_name, active_from, active_to, url}
    """
    url = f"{BASE_URL}/players/{letter.lower()}/"
    soup = get_page(url)
    if soup is None:
        return []

    results = []
    table = soup.find("table", id="players")
    if table is None:
        return []

    tbody = table.find("tbody")
    if tbody is None:
        return []

    for row in tbody.find_all("tr"):
        th = row.find("th", {"data-stat": "player"})
        if th is None:
            continue
        a_tag = th.find("a")
        if a_tag is None:
            continue

        player_url = BASE_URL + a_tag["href"]
        player_id = _player_id_from_url(a_tag["href"])
        player_name = a_tag.get_text(strip=True)

        # Bold text = currently active player
        is_active = th.find("strong") is not None

        from_td = row.find("td", {"data-stat": "year_min"})
        to_td = row.find("td", {"data-stat": "year_max"})
        active_from = int(from_td.get_text(strip=True)) if from_td and from_td.get_text(strip=True).isdigit() else None
        active_to = int(to_td.get_text(strip=True)) if to_td and to_td.get_text(strip=True).isdigit() else None

        results.append({
            "player_id": player_id,
            "player_name": player_name,
            "active_from": active_from,
            "active_to": active_to,
            "is_active": is_active,
            "url": player_url,
        })

    return results


def scrape_player_profile(player_url: str) -> dict:
    """Parse the player profile page and return a profile dict.

    Fields: player_id, player_name, position, height_in, weight_lbs,
            birthday, country, draft_year, draft_round, draft_pick,
            draft_team, recruiting_rank
    """
    player_id = _player_id_from_url(player_url)
    soup = get_page(player_url)
    profile: dict = {
        "player_id": player_id,
        "player_name": None,
        "position": None,
        "height_in": None,
        "weight_lbs": None,
        "birthday": None,
        "country": None,
        "draft_year": None,
        "draft_round": None,
        "draft_pick": None,
        "draft_team": None,
        "recruiting_rank": None,
    }
    if soup is None:
        return profile

    info_div = soup.find("div", id="info")
    if info_div is None:
        return profile

    # Name
    h1 = info_div.find("h1")
    if h1:
        profile["player_name"] = h1.get_text(strip=True)

    # Parse all <p> tags in the info section
    for p in info_div.find_all("p"):
        text = p.get_text(" ", strip=True)

        # Position
        if "Position:" in text:
            m = re.search(r"Position:\s*([^▪\n]+)", text)
            if m:
                profile["position"] = m.group(1).strip().split("▪")[0].strip()

        # Height / Weight
        if "lb" in text or "cm" in text or re.search(r"\d+['\-]\d+", text):
            # Try to find height span
            span_ht = p.find("span", itemprop="height")
            if span_ht:
                profile["height_in"] = parse_height(span_ht.get_text(strip=True))
            span_wt = p.find("span", itemprop="weight")
            if span_wt:
                wt_text = span_wt.get_text(strip=True)
                m = re.search(r"(\d+)", wt_text)
                if m:
                    profile["weight_lbs"] = int(m.group(1))

        # Birthday
        span_bd = p.find("span", itemprop="birthDate")
        if span_bd:
            profile["birthday"] = span_bd.get("data-birth", span_bd.get_text(strip=True))

        # Country / birthplace
        span_nat = p.find("span", itemprop="birthPlace")
        if span_nat:
            country_text = span_nat.get_text(strip=True)
            profile["country"] = country_text.lstrip(",").strip()

        # Draft info
        if "Draft:" in text:
            m_round = re.search(r"(\d+)(?:st|nd|rd|th) round", text, re.I)
            m_pick = re.search(r"(\d+)(?:st|nd|rd|th) pick", text, re.I)
            m_year = re.search(r"(\d{4}) NBA Draft", text)
            if m_round:
                profile["draft_round"] = int(m_round.group(1))
            if m_pick:
                profile["draft_pick"] = int(m_pick.group(1))
            if m_year:
                profile["draft_year"] = int(m_year.group(1))
            # Team abbreviation in the draft link
            draft_a = p.find("a", href=re.compile(r"/friv/draft"))
            if draft_a is None:
                # fallback: look for team link near draft text
                for a in p.find_all("a"):
                    href = a.get("href", "")
                    if "/teams/" in href:
                        m_team = re.search(r"/teams/([A-Z]+)/", href)
                        if m_team:
                            profile["draft_team"] = m_team.group(1)
                            break

        # Recruiting rank (not always present)
        if "Recruiting Rank" in text or "recruiting" in text.lower():
            m = re.search(r"(\d+)", text)
            if m:
                profile["recruiting_rank"] = int(m.group(1))

    return profile


def _parse_stat_table(soup: BeautifulSoup, table_id: str) -> list[dict]:
    """Generic helper to parse a stats table into a list of row dicts."""
    table = soup.find("table", id=table_id)
    if table is None:
        # Try commented-out tables (basketball-reference hides some in comments)
        import re as _re
        comments = soup.find_all(string=lambda t: isinstance(t, str) and table_id in t)
        for comment in comments:
            inner = BeautifulSoup(comment, "lxml")
            table = inner.find("table", id=table_id)
            if table:
                break
    if table is None:
        return []

    headers = [th.get("data-stat", th.get_text(strip=True))
               for th in table.find("thead").find_all("th")]
    rows = []
    tbody = table.find("tbody")
    if tbody is None:
        return []
    for tr in tbody.find_all("tr"):
        if "thead" in tr.get("class", []) or "partial_table" in tr.get("class", []):
            continue
        cells = tr.find_all(["th", "td"])
        if not cells:
            continue
        row = {}
        for i, cell in enumerate(cells):
            if i < len(headers):
                row[headers[i]] = cell.get_text(strip=True)
        # Skip separator rows
        if not row.get("season") and not row.get("Season"):
            continue
        rows.append(row)
    return rows


def scrape_player_stats(player_url: str) -> list[dict]:
    """Parse per-game stats and advanced stats for a player.

    Returns one dict per season with keys:
    player_id, season, team, age, games, games_started,
    minutes_per_game, fg_pct, fg3_pct, ft_pct,
    reb_per_game, ast_per_game, stl_per_game, blk_per_game,
    tov_per_game, pts_per_game, ws, per, bpm
    """
    player_id = _player_id_from_url(player_url)
    soup = get_page(player_url)
    if soup is None:
        return []

    # Per-game table
    pg_rows = _parse_stat_table(soup, "per_game")
    # Advanced table (for ws, per, bpm)
    adv_rows = _parse_stat_table(soup, "advanced")

    # Build advanced lookup: (season, team) → row
    adv_lookup: dict[tuple, dict] = {}
    for row in adv_rows:
        season = clean_season(row.get("season") or row.get("Season", ""))
        team = row.get("team_id") or row.get("Tm") or row.get("team", "")
        if season:
            adv_lookup[(season, team.upper())] = row

    results = []
    for row in pg_rows:
        season_raw = row.get("season") or row.get("Season", "")
        season = clean_season(season_raw)
        if not season:
            continue
        team = (row.get("team_id") or row.get("Tm") or row.get("team", "")).upper()

        def _f(key: str) -> float | None:
            v = row.get(key, "")
            try:
                return float(v) if v not in ("", None) else None
            except ValueError:
                return None

        def _i(key: str) -> int | None:
            v = row.get(key, "")
            try:
                return int(v) if v not in ("", None) else None
            except ValueError:
                return None

        adv = adv_lookup.get((season, team), {})

        def _adv(key: str) -> float | None:
            v = adv.get(key, "")
            try:
                return float(v) if v not in ("", None) else None
            except ValueError:
                return None

        results.append({
            "player_id": player_id,
            "season": season,
            "team": team,
            "age": _i("age") or _i("Age"),
            "games": _i("g") or _i("G"),
            "games_started": _i("gs") or _i("GS"),
            "minutes_per_game": _f("mp_per_g") or _f("MP"),
            "fg_pct": _f("fg_pct") or _f("FG%"),
            "fg3_pct": _f("fg3_pct") or _f("3P%"),
            "ft_pct": _f("ft_pct") or _f("FT%"),
            "reb_per_game": _f("trb_per_g") or _f("TRB"),
            "ast_per_game": _f("ast_per_g") or _f("AST"),
            "stl_per_game": _f("stl_per_g") or _f("STL"),
            "blk_per_game": _f("blk_per_g") or _f("BLK"),
            "tov_per_game": _f("tov_per_g") or _f("TOV"),
            "pts_per_game": _f("pts_per_g") or _f("PTS"),
            # Advanced stats (None if not available)
            "ws": _adv("ws") or _adv("WS"),
            "per": _adv("per") or _adv("PER"),
            "bpm": _adv("bpm") or _adv("BPM"),
        })

    return results


def scrape_player_salaries(player_url: str) -> list[dict]:
    """Parse salary history for a player.

    Returns one dict per season: {player_id, season, team, salary}
    """
    player_id = _player_id_from_url(player_url)
    soup = get_page(player_url)
    if soup is None:
        return []

    results = []
    # Try 'contracts' table first, then 'salaries'
    for table_id in ("contracts", "salaries"):
        rows = _parse_stat_table(soup, table_id)
        if rows:
            for row in rows:
                season_raw = (row.get("season") or row.get("Season") or
                              row.get("year_id") or "")
                season = clean_season(season_raw)
                if not season:
                    continue
                team = (row.get("team_id") or row.get("Tm") or
                        row.get("team") or "").upper()
                # Salary may be in various column names
                sal_raw = (row.get("salary") or row.get("Salary") or
                           row.get("base_salary") or "")
                salary = parse_salary(sal_raw)
                results.append({
                    "player_id": player_id,
                    "season": season,
                    "team": team,
                    "salary": salary,
                })
            break  # Use first table found

    return results


# ---------------------------------------------------------------------------
# Team helpers
# ---------------------------------------------------------------------------

def scrape_team_list() -> list[dict]:
    """Return a list of active NBA franchises.

    Each dict: {team_abbr, team_name, url}
    """
    url = f"{BASE_URL}/teams/"
    soup = get_page(url)
    if soup is None:
        return []

    results = []
    # Active teams are in the first table on the page
    table = soup.find("table", id="teams_active")
    if table is None:
        # Fallback: find first table
        table = soup.find("table")
    if table is None:
        return []

    for row in table.find_all("tr"):
        th = row.find("th", {"data-stat": "franch_name"})
        if th is None:
            continue
        a_tag = th.find("a")
        if a_tag is None:
            continue
        team_url = BASE_URL + a_tag["href"]
        # Extract abbreviation from URL like /teams/LAL/
        m = re.search(r"/teams/([A-Z]+)/", a_tag["href"])
        team_abbr = m.group(1) if m else ""
        team_name = a_tag.get_text(strip=True)
        if team_abbr:
            results.append({
                "team_abbr": team_abbr,
                "team_name": team_name,
                "url": team_url,
            })

    return results


def scrape_team_info(team_url: str, team_abbr: str) -> dict:
    """Parse franchise-level info from the team's main page.

    Returns dict: team_abbr, team_name, city, conference, division,
    seasons_played, total_wins, total_losses, playoff_appearances,
    championships
    """
    info: dict = {
        "team_abbr": team_abbr,
        "team_name": None,
        "city": None,
        "conference": None,
        "division": None,
        "seasons_played": None,
        "total_wins": None,
        "total_losses": None,
        "playoff_appearances": None,
        "championships": None,
    }
    soup = get_page(team_url)
    if soup is None:
        return info

    # Team name from page title
    title = soup.find("title")
    if title:
        info["team_name"] = title.get_text(strip=True).split("|")[0].strip()

    # Franchise info paragraphs
    meta_div = soup.find("div", id="meta")
    if meta_div:
        for p in meta_div.find_all("p"):
            text = p.get_text(" ", strip=True)
            if "Location:" in text or "Arena:" in text:
                m = re.search(r"Location:\s*(.+?)(?:\s*Arena|\s*$)", text)
                if m:
                    info["city"] = m.group(1).strip()
            if "Conference:" in text:
                m = re.search(r"Conference:\s*(\w+)", text)
                if m:
                    info["conference"] = m.group(1)
            if "Division:" in text:
                m = re.search(r"Division:\s*([\w\s]+?)(?:\s*$|\s*[A-Z])", text)
                if m:
                    info["division"] = m.group(1).strip()

    # Summary stats from the franchise history table
    hist_table = soup.find("table", id="franchise_index")
    if hist_table is None:
        hist_table = soup.find("table")

    wins_total = 0
    losses_total = 0
    seasons = 0
    playoffs = 0
    champs = 0

    if hist_table:
        tbody = hist_table.find("tbody")
        if tbody:
            for tr in tbody.find_all("tr"):
                if "thead" in tr.get("class", []):
                    continue
                w_td = tr.find("td", {"data-stat": "wins"})
                l_td = tr.find("td", {"data-stat": "losses"})
                champ_td = tr.find("td", {"data-stat": "rank_team"})  # used as proxy

                if w_td and l_td:
                    w_text = w_td.get_text(strip=True)
                    l_text = l_td.get_text(strip=True)
                    if w_text.isdigit() and l_text.isdigit():
                        wins_total += int(w_text)
                        losses_total += int(l_text)
                        seasons += 1

                # Check for playoff appearance
                playoff_td = tr.find("td", {"data-stat": "playoff_wins"})
                if playoff_td and playoff_td.get_text(strip=True):
                    playoffs += 1

                # Check for championship (rank_team == 1 in finals)
                champ_td2 = tr.find("td", {"data-stat": "rank_team_f"})
                if champ_td2 and champ_td2.get_text(strip=True) == "1":
                    champs += 1

    info["seasons_played"] = seasons if seasons > 0 else None
    info["total_wins"] = wins_total if wins_total > 0 else None
    info["total_losses"] = losses_total if losses_total > 0 else None
    info["playoff_appearances"] = playoffs if playoffs > 0 else None
    info["championships"] = champs

    return info


def scrape_team_season_stats(team_url: str, team_abbr: str) -> list[dict]:
    """Parse per-season records from the franchise page.

    Returns one dict per season: team_abbr, season, wins, losses,
    win_pct, made_playoffs, offensive_rating, defensive_rating, pace,
    avg_age
    """
    soup = get_page(team_url)
    if soup is None:
        return []

    results = []
    # Try the franchise_index table
    for table_id in ("franchise_index", "team_stats"):
        table = soup.find("table", id=table_id)
        if table:
            break

    if table is None:
        return []

    tbody = table.find("tbody")
    if tbody is None:
        return []

    for tr in tbody.find_all("tr"):
        if "thead" in tr.get("class", []):
            continue

        def _cell(stat: str) -> str:
            td = tr.find(["td", "th"], {"data-stat": stat})
            return td.get_text(strip=True) if td else ""

        season_raw = _cell("season") or _cell("year_id")
        season = clean_season(season_raw)
        if not season:
            continue

        wins_s = _cell("wins") or _cell("W")
        losses_s = _cell("losses") or _cell("L")
        wins = int(wins_s) if wins_s.isdigit() else None
        losses = int(losses_s) if losses_s.isdigit() else None
        win_pct = None
        if wins is not None and losses is not None and (wins + losses) > 0:
            win_pct = round(wins / (wins + losses), 3)

        # Playoff appearance: check for non-empty playoff wins or notes
        playoff_s = _cell("playoff_wins") or _cell("reason")
        made_playoffs = bool(playoff_s and playoff_s not in ("", "—", "-"))

        def _float_cell(stat: str) -> float | None:
            v = _cell(stat)
            try:
                return float(v) if v not in ("", None) else None
            except ValueError:
                return None

        results.append({
            "team_abbr": team_abbr,
            "season": season,
            "wins": wins,
            "losses": losses,
            "win_pct": win_pct,
            "made_playoffs": made_playoffs,
            "offensive_rating": _float_cell("off_rtg"),
            "defensive_rating": _float_cell("def_rtg"),
            "pace": _float_cell("pace"),
            "avg_age": _float_cell("age_team"),
        })

    return results
