#!/usr/bin/env python
# coding: utf-8

"""
nb_to_cochin.py
---------------
Links persons from the Naamboekjes (NB) dataset to persons in the Cochin
census dataset using fuzzy name matching.

Cross-dataset year pairs compared:
    NB 1730 → Cochin 1725 / 1740
    NB 1738 → Cochin 1740
    NB 1751 → Cochin 1745 / 1755
    NB 1760 → Cochin 1760 / 1765
    NB 1779 → Cochin 1775
"""

import sqlite3

import pandas as pd
from rapidfuzz import fuzz, process

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

DB_PATH = "globPersons.db"
OUTPUT_FILE = "nb_to_cochin_links.csv"
THRESHOLD = 87

BEING_DEAD_EVENT = (
    "https://github.com/globalise-huygens/nlp-event-detection/wiki#beingdead"
)

NB_RECONSTRUCTION_SOURCE = "https://www.zotero.org/groups/4678659/items/4gpl45z4"
COCHIN_RECONSTRUCTION_SOURCE = "https://www.zotero.org/groups/4678659/items/awd4ct6l"

COCHIN_URL_TO_YEAR = {
    "https://www.zotero.org/groups/4678659/items/q8uhyee5": "1700",
    "https://www.zotero.org/groups/4678659/items/v39njnba": "1715",
    "https://www.zotero.org/groups/4678659/items/rdtw6j5n": "1725",
    "https://www.zotero.org/groups/4678659/items/uucbv7xu": "1740",
    "https://www.zotero.org/groups/4678659/items/urdptxad": "1745",
    "https://www.zotero.org/groups/4678659/items/2dfbskfv": "1755",
    "https://www.zotero.org/groups/4678659/items/qby4i5wp": "1760",
    "https://www.zotero.org/groups/4678659/items/xu6ymlhw": "1765",
    "https://www.zotero.org/groups/4678659/items/8g6ugnn5": "1775",
}

# NB years mapped to the Cochin years they should be compared against
NB_TO_COCHIN_PAIRS = [
    ("1730", "1725"),
    ("1730", "1740"),
    ("1738", "1740"),
    ("1751", "1745"),
    ("1751", "1755"),
    ("1760", "1760"),
    ("1760", "1765"),
    ("1779", "1775"),
]


# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------

def load_nb_data(db_path: str) -> dict[str, pd.DataFrame]:
    """
    Load Naamboekjes persons active at location GLOB_299.

    Each year's DataFrame has columns: uri, appellation, annotationDate.
    Column 'uri' is normalised to lowercase to match the Cochin frames.
    """
    query = """
        SELECT uri, appellation, annotationDate
        FROM appellations
        WHERE uri IN (
            SELECT DISTINCT uri
            FROM activeAs
            WHERE location = 'GLOB_299'
              AND reconstruction_source = ?
        )
        AND annotationDate = ?
    """
    nb_years = ["1730", "1738", "1751", "1760", "1779"]
    dataframes: dict[str, pd.DataFrame] = {}

    conn = sqlite3.connect(db_path)
    try:
        for year in nb_years:
            df = pd.read_sql_query(query, conn, params=(NB_RECONSTRUCTION_SOURCE, year))
            # Normalise column name so both datasets use 'uri'
            df.columns = [c.lower() for c in df.columns]
            dataframes[year] = df
            print(f"  [NB]     {year}: {len(df)} rows loaded")
    finally:
        conn.close()

    return dataframes


def load_cochin_data(db_path: str) -> dict[str, pd.DataFrame]:
    """
    Load Cochin census persons with gender, ethnicity, occupation, status,
    and a deceased flag derived from the events table.
    """
    query = """
        SELECT
            p.uri,
            p.appellation,
            p.annotationDate,
            p.gender,
            p.ethnicity,
            o.occupation_list,
            s.status,
            ev.event
        FROM (
            SELECT
                a.uri,
                a.appellation,
                a.annotationDate,
                g.identity AS gender,
                e.identity AS ethnicity
            FROM appellations a
            LEFT JOIN identities g
                ON a.uri = g.uri
               AND g.identityType = 'https://digitaalerfgoed.poolparty.biz/globalise/bfd9751f-b665-48bc-99e6-6a9b89e22e85'
            LEFT JOIN identities e
                ON a.uri = e.uri
               AND e.identityType = 'https://digitaalerfgoed.poolparty.biz/globalise/8350c460-ad49-40c8-9e9e-987fb30ff176'
            WHERE a.observation_source = ?
        ) AS p
        LEFT JOIN (
            SELECT URI AS person_id,
                   GROUP_CONCAT(activity, '|') AS occupation_list
            FROM activeAs
            WHERE observation_source = ?
            GROUP BY URI
        ) AS o ON p.uri = o.person_id
        LEFT JOIN (
            SELECT uri, status
            FROM statuses
            WHERE observation_source = ?
        ) AS s ON s.uri = p.uri
        LEFT JOIN (
            SELECT uri, event
            FROM events
            WHERE observation_source = ?
              AND event = ?
        ) AS ev ON ev.uri = p.uri
    """

    conn = sqlite3.connect(db_path)
    dataframes: dict[str, pd.DataFrame] = {}

    try:
        sources_df = pd.read_sql_query(
            "SELECT DISTINCT observation_source FROM appellations WHERE reconstruction_source = ?",
            conn,
            params=(COCHIN_RECONSTRUCTION_SOURCE,),
        )
        for source in sources_df["observation_source"]:
            year = COCHIN_URL_TO_YEAR.get(source)
            if year is None:
                print(f"  [warn] Unknown source URL, skipping: {source}")
                continue
            df = pd.read_sql_query(
                query,
                conn,
                params=(source, source, source, source, BEING_DEAD_EVENT),
            )
            df["is_dead"] = df["event"].notna() & (df["event"] == BEING_DEAD_EVENT)
            dataframes[year] = df
            dead_n = df["is_dead"].sum()
            print(f"  [Cochin] {year}: {len(df)} rows loaded ({dead_n} deceased)")
    finally:
        conn.close()

    return dataframes


def load_relations(db_path: str, reconstruction_source: str) -> set:
    """
    Return a set of frozenset({uri_a, uri_b}) pairs for all persons that are
    explicitly related in the database.  Related persons are by definition
    distinct and must never be merged.
    """
    conn = sqlite3.connect(db_path)
    try:
        sources_df = pd.read_sql_query(
            "SELECT DISTINCT observation_source FROM appellations WHERE reconstruction_source = ?",
            conn,
            params=(reconstruction_source,),
        )
        sources_list = sources_df["observation_source"].tolist()
        if not sources_list:
            return set()

        placeholders = ",".join("?" * len(sources_list))
        df = pd.read_sql_query(
            f"SELECT uri, otherPerson FROM relations WHERE observation_source IN ({placeholders})",
            conn,
            params=sources_list,
        )
        # Normalise to lowercase — SQLite may return columns in any case
        df.columns = [c.lower() for c in df.columns]
    except Exception as exc:
        print(f"  [warn] Could not load relations table: {exc}")
        return set()
    finally:
        conn.close()

    pairs = {
        frozenset({row["uri"], row["otherperson"]})
        for _, row in df.iterrows()
        if pd.notna(row["uri"]) and pd.notna(row["otherperson"])
    }
    print(f"  Loaded {len(pairs)} relation pairs.")
    return pairs


# ---------------------------------------------------------------------------
# Matching helpers
# ---------------------------------------------------------------------------

def _normalise_gender(val) -> str | None:
    """Return the gender string, or None if absent/null."""
    if val is None:
        return None
    if isinstance(val, float) and pd.isna(val):
        return None
    s = str(val).strip()
    return s if s else None


def compare_knockout(l, r, relation_pairs: set | None = None) -> bool:
    """
    Return False if the pair should be vetoed, True if it may proceed.

    Veto conditions
    ---------------
    1. Both appellations must contain a space (multi-part names only).
    2. Ethnicity mismatch when both sides have a value.
    3. Gender mismatch when both sides have a known, differing value.
    4. The two URIs appear together in the relations table (distinct persons).
    """
    if " " not in l.appellation or " " not in r.appellation:
        return False

    if getattr(l, "ethnicity", None) and getattr(r, "ethnicity", None):
        if l.ethnicity != r.ethnicity:
            return False

    g_l = _normalise_gender(getattr(l, "gender", None))
    g_r = _normalise_gender(getattr(r, "gender", None))
    if g_l is not None and g_r is not None and g_l != g_r:
        return False

    if relation_pairs is not None:
        if frozenset({l.uri, r.uri}) in relation_pairs:
            return False

    return True


def best_candidate(
    appellation: str,
    df_candidates: pd.DataFrame,
    threshold: int = 70,
) -> pd.DataFrame | None:
    """
    Return up to 5 rows from df_candidates whose appellation fuzzy-matches
    *appellation* above *threshold*, sorted best-first.  Returns None when
    there are no matches.
    """
    if df_candidates.empty:
        return None

    matches = process.extract(
        appellation,
        df_candidates["appellation"],
        scorer=fuzz.WRatio,
        limit=5,
        score_cutoff=threshold,
    )
    if not matches:
        return None

    top_rows = df_candidates.iloc[[m[2] for m in matches]].copy()
    top_rows["similarity_score"] = [m[1] for m in matches]
    return top_rows.sort_values("similarity_score", ascending=False)


# ---------------------------------------------------------------------------
# Core comparison
# ---------------------------------------------------------------------------

def compare_dataframes(
    df_from: pd.DataFrame,
    df_to: pd.DataFrame,
    threshold: int = 88,
    relation_pairs: set | None = None,
    benchmark_against: int | None = None,
) -> pd.DataFrame:
    """
    Match every person in *df_from* to the best candidate in *df_to*.

    Deceased persons in df_to are excluded from the candidate pool.
    Pairs vetoed by compare_knockout (gender/ethnicity/relations) are skipped.

    Parameters
    ----------
    df_from : DataFrame
        Source persons (e.g. a Naamboekjes year).
    df_to : DataFrame
        Target persons (e.g. a Cochin year).
    threshold : int
        Minimum fuzzy similarity score to consider a candidate.
    relation_pairs : set, optional
        Frozenset pairs of URIs that must never be merged.
    benchmark_against : int, optional
        When provided, also run matching at this threshold and annotate each
        row with 'new', 'unchanged', or 'removed' relative to the benchmark.

    Returns
    -------
    DataFrame with columns: uri_from, appellation_from, uri_to,
    appellation_to, similarity_score, [change].
    """

    def get_matches(thresh: int) -> pd.DataFrame:
        living_df_to = (
            df_to[~df_to["is_dead"]] if "is_dead" in df_to.columns else df_to
        )
        rows = []
        for _, row in df_from.iterrows():
            candidates = best_candidate(row.appellation, living_df_to, threshold=thresh)
            if candidates is None:
                continue
            for _, c in candidates.iterrows():
                if compare_knockout(row, c, relation_pairs=relation_pairs):
                    rows.append(
                        {
                            "uri_from": row.uri,
                            "appellation_from": row.appellation,
                            "uri_to": c.uri,
                            "appellation_to": c.appellation,
                            "similarity_score": c.similarity_score,
                        }
                    )
                    break  # first passing candidate wins
        return pd.DataFrame(rows)

    current = get_matches(threshold)

    if benchmark_against is None:
        return current

    # --- benchmark comparison ---
    benchmark = get_matches(benchmark_against)

    current_links = (
        set(zip(current.uri_from, current.uri_to)) if not current.empty else set()
    )
    benchmark_links = (
        set(zip(benchmark.uri_from, benchmark.uri_to)) if not benchmark.empty else set()
    )

    new_links = current_links - benchmark_links
    removed_links = benchmark_links - current_links

    if not current.empty:
        current["change"] = current.apply(
            lambda r: "new" if (r.uri_from, r.uri_to) in new_links else "unchanged",
            axis=1,
        )

    if removed_links:
        removed_df = benchmark[
            benchmark.apply(
                lambda r: (r.uri_from, r.uri_to) in removed_links, axis=1
            )
        ].copy()
        removed_df["change"] = "removed"
        current = pd.concat([current, removed_df], ignore_index=True)

    if not current.empty:
        order = {"new": 0, "unchanged": 1, "removed": 2}
        current["_sort"] = current["change"].map(order)
        current = (
            current.sort_values("_sort")
            .drop("_sort", axis=1)
            .reset_index(drop=True)
        )

    return current


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main(
    db_path: str = DB_PATH,
    output_file: str = OUTPUT_FILE,
    threshold: int = THRESHOLD,
) -> pd.DataFrame:
    print("=" * 60)
    print("NB → COCHIN RECORD LINKING PIPELINE")
    print("=" * 60)

    print("\n[1/4] Loading Naamboekjes data...")
    dataframes_nb = load_nb_data(db_path)

    print("\n[2/4] Loading Cochin data...")
    dataframes_c = load_cochin_data(db_path)

    print("\n[3/4] Loading relation pairs (Cochin)...")
    relation_pairs = load_relations(db_path, COCHIN_RECONSTRUCTION_SOURCE)

    print(f"\n[4/4] Matching NB → Cochin (threshold={threshold})...")
    all_results = []

    for nb_year, cochin_year in NB_TO_COCHIN_PAIRS:
        if nb_year not in dataframes_nb:
            print(f"  [skip] NB {nb_year} not loaded")
            continue
        if cochin_year not in dataframes_c:
            print(f"  [skip] Cochin {cochin_year} not loaded")
            continue

        print(f"  NB {nb_year} → Cochin {cochin_year}...", end=" ")
        result = compare_dataframes(
            dataframes_nb[nb_year],
            dataframes_c[cochin_year],
            threshold=threshold,
            relation_pairs=relation_pairs,
        )
        result.insert(0, "nb_year", nb_year)
        result.insert(1, "cochin_year", cochin_year)
        print(f"{len(result)} links")
        all_results.append(result)

    if not all_results:
        print("\nNo links found.")
        return pd.DataFrame()

    combined = pd.concat(all_results, ignore_index=True)
    combined.to_csv(output_file, index=False)

    print(f"\n{'=' * 60}")
    print("RESULTS SUMMARY")
    print(f"{'=' * 60}")
    print(f"Total links : {len(combined)}")
    print(f"Output file : {output_file}")
    print("\nLinks per pair:")
    print(combined.groupby(["nb_year", "cochin_year"]).size().to_string())
    print(f"{'=' * 60}")

    return combined


if __name__ == "__main__":
    main()
