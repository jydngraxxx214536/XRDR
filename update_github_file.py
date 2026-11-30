
import os
import re
import time
import unicodedata
from datetime import date, datetime, timedelta, timezone

import requests
from github import Github, GithubException


# ============================================================
# KONFIGURASI
# ============================================================

GITHUB_TOKEN = os.getenv("GITHUB_PAT")
DEST_REPO = "jydngraxxx214536/XRDR"
GIT_BRANCH = "main"

SOURCE_NASIONAL_URL = (
    "https://raw.githubusercontent.com/"
    "luthfikenteng/Ina/refs/heads/main/konsumen"
)

SOURCE_XAFFIN_URL = (
    "https://raw.githubusercontent.com/Xaffin/-/refs/heads/main/"
    "%E0%B8%A3%E0%B9%88%E0%B8%B3%E0%B8%A3%E0%B8%A7%E0%B8%A2"
)

FILE_PREFIX = "CS"
FILE_DATE = "28NOVEMBER2027"
FILE_COUNT = 100

COMMIT_MSG = "Auto sync NASIONAL OLAHRAGA FILM"
REQUEST_TIMEOUT = 45
SLEEP_BETWEEN_COMMITS_SEC = 0.7

JAKARTA_TZ = timezone(timedelta(hours=7))
EXPIRE_HOUR_LOCAL = 13
EXPIRE_MINUTE_LOCAL = 0

ACTIVE_FOOTER = "CS281127"
EXPIRED_FOOTER = "Chat admin untuk memperpanjang masa aktif"


# ============================================================
# COVER NASIONAL
# ============================================================

CUSTOM_COVERS = {
    "GTV V+": "https://i.imgur.com/1j9g86q.jpeg",
    "GTV": "https://i.imgur.com/1j9g86q.jpeg",
    "RCTI": "https://i.imgur.com/eb6Wra7.jpeg",
    "RCTI V+": "https://i.imgur.com/eb6Wra7.jpeg",
    "MNC TV": "https://i.imgur.com/PJHcc0j.jpeg",
    "MNC TV V+": "https://i.imgur.com/PJHcc0j.jpeg",
    "SCTV": "https://i.imgur.com/9RUj0gR.jpeg",
    "SCTV HD": "https://i.imgur.com/9RUj0gR.jpeg",
    "INDOSIAR": "https://i.imgur.com/SnCQIMq.jpeg",
    "MENTARI TV": "https://i.imgur.com/YlhJSPq.jpeg",
    "ANTV HD": "https://i.imgur.com/0TKN3pR.jpeg",
    "ANTV": "https://i.imgur.com/0TKN3pR.jpeg",
    "MOJI TV": "https://i.imgur.com/iNTibXI.jpeg",
    "MOJI TV DIGITAL": "https://i.imgur.com/iNTibXI.jpeg",
    "VTV": "https://i.imgur.com/SWg3p8J.jpeg",
    "TRANSTV HD": "https://i.imgur.com/amkNN9n.jpeg",
    "TRANS7 HD": "https://i.imgur.com/i0qWIwc.jpeg",
    "MD TV 1": "https://i.imgur.com/Z6jlKBT.jpeg",
    "MD TV": "https://i.imgur.com/Z6jlKBT.jpeg",
    "METRO TV": "https://i.imgur.com/HKzdpI7.jpeg",
    "MAGNA CHANNEL": "https://i.imgur.com/uniaGIQ.jpeg",
    "TV ONE": "https://i.imgur.com/Z791h18.jpeg",
    "KOMPAS TV": "https://i.imgur.com/i2o376v.jpeg",
    "INEWS": "https://i.imgur.com/9g1DpyS.jpeg",
    "INEWS HD": "https://i.imgur.com/9g1DpyS.jpeg",
    "SINDONEWS": "https://i.imgur.com/icMYWL3.jpeg",
    "GARUDA TV": "https://i.imgur.com/FArhqUo.jpeg",
    "CNN INDONESIA": "https://i.imgur.com/2qBDhi7.jpeg",
    "CNBC INDONESIA": "https://i.imgur.com/zvnVWtK.jpeg",
    "BTV": "https://i.imgur.com/9u7x4ox.jpeg",
    "RTV": "https://i.imgur.com/b3Qy0WL.jpeg",
    "NUSANTARA TV": "https://i.imgur.com/953V5rF.jpeg",
    "IDX": "https://i.imgur.com/xA1xmlK.jpeg",
    "METRO GLOBAL NETWORK": "https://i.imgur.com/HKzdpI7.jpeg",
    "BERITASATU": "https://i.imgur.com/RvYX81v.jpeg",
    "SINPO TV": "https://i.imgur.com/xDpm5cq.jpeg",
    "INDONESIANA TV": "https://i.imgur.com/MY9p31g.jpeg",
    "TVRI NASIONAL": "https://i.imgur.com/u8JbQks.jpeg",
    "TVRI WORLD": "https://i.imgur.com/u8JbQks.jpeg",
    "TVRI SPORT": "https://i.imgur.com/u8JbQks.jpeg",
    "TV KESEHATAN": "",
    "UGTV": "",
    "KTV": "",
}


# ============================================================
# 5 CHANNEL NASIONAL DARI XAＦＦIN
# JUDUL BERSIH TANPA EMBLEM DAN KETERANGAN
# ============================================================

NASIONAL_XAFFIN_CHANNELS = [
    {
        "key": "mentari",
        "aliases": ["MENTARI TV"],
        "title": "MENTARI TV",
        "cover": "https://i.imgur.com/YlhJSPq.jpeg",
        "group": "NASIONAL;ANAK",
    },
    {
        "key": "inews",
        "aliases": ["INEWS"],
        "title": "INEWS",
        "cover": "https://i.imgur.com/9g1DpyS.jpeg",
        "group": "NASIONAL",
    },
    {
        "key": "sctv",
        "aliases": ["SCTV"],
        "title": "SCTV",
        "cover": "https://i.imgur.com/9RUj0gR.jpeg",
        "group": "NASIONAL",
    },
    {
        "key": "indosiar",
        "aliases": ["INDOSIAR"],
        "title": "INDOSIAR",
        "cover": "https://i.imgur.com/SnCQIMq.jpeg",
        "group": "NASIONAL",
    },
    {
        "key": "antv",
        "aliases": ["ANTV"],
        "title": "ANTV",
        "cover": "https://i.imgur.com/0TKN3pR.jpeg",
        "group": "NASIONAL",
    },
]


# ============================================================
# CHANNEL OLAHRAGA
# ============================================================

SPORT_CHANNELS = [
    {
        "key": "spotv1",
        "source_names": ["SPOTV 1️⃣(🏆AIOS )"],
        "title": "Spotv",
        "cover": "https://i.imgur.com/u9r8T88.jpeg",
    },
    {
        "key": "spotv2",
        "source_names": ["SPOTV 2️⃣(🏆AIOS C)"],
        "title": "SPotv 2",
        "cover": "https://i.imgur.com/l04npzc.jpeg",
    },
    {
        "key": "soccer",
        "source_names": ["SOCCER_CHANNEL 0️⃣ (🏆AIOS)"],
        "title": "Soccer Channel",
        "cover": "https://i.imgur.com/k1Z48o9.jpeg",
    },
    {
        "key": "sportstar1",
        "source_names": ["SPORTSTARS 1️⃣ (🏆AIOS)"],
        "title": "Sportstar 1",
        "cover": "https://i.imgur.com/hLe7yJv.jpeg",
    },
    {
        "key": "sportstar2",
        "source_names": ["SPORTSTARS 2️⃣ (🏆AIOS)"],
        "title": "Sportstar 2",
        "cover": "https://i.imgur.com/CckGZQk.jpeg",
    },
    {
        "key": "sportstar3",
        "source_names": ["SPORTSTARS 3️⃣ (🏆AIOS)"],
        "title": "Sportstar 3",
        "cover": "https://i.imgur.com/o163nzI.jpeg",
    },
    {
        "key": "bein1",
        "source_names": ["🔢Bein Sports 1 (🏆AIOS 🇮🇩)"],
        "title": "Bein sport 1",
        "cover": "https://i.imgur.com/gzf2tHN.jpeg",
    },
    {
        "key": "bein2",
        "source_names": ["🔢Bein Sports 2 (🏆AIOS 🇮🇩)"],
        "title": "Bein sport 2",
        "cover": "https://i.imgur.com/6EhsRmG.jpeg",
    },
    {
        "key": "bein3",
        "source_names": ["🔢Bein Sports 3 (🏆AIOS 🇮🇩)"],
        "title": "Bein sport 3",
        "cover": "https://i.imgur.com/3B2l1SF.jpeg",
    },
]


# ============================================================
# CHANNEL FILM
# ============================================================

FILM_CHANNELS = [
    {
        "key": "axn",
        "source_names": ["AXN"],
        "title": "Axn",
        "cover": "https://i.imgur.com/ZoXoR9r.jpeg",
    },
    {
        "key": "celestial_classic",
        "source_names": ["CCM", "Celestial Classic"],
        "title": "Celestial Classic Movies",
        "cover": "https://i.imgur.com/IV78ZRf.jpeg",
    },
    {
        "key": "celestial_movies",
        "source_names": ["CELESTIAL MOVIES"],
        "title": "Celestial Movies",
        "cover": "https://i.imgur.com/LEmAMcq.jpeg",
    },
    {
        "key": "galaxy_premium",
        "source_names": ["GALAXY PREMIUM"],
        "title": "Galaxy Premium",
        "cover": "https://i.imgur.com/3k9XGtF.jpeg",
    },
    {
        "key": "galaxy",
        "source_names": ["GALAXY"],
        "title": "Galaxy",
        "cover": "https://i.imgur.com/S2jdRet.jpeg",
    },
    {
        "key": "tvn_movies",
        "source_names": ["TVN MOVIES"],
        "title": "Tvn movies",
        "cover": "https://i.imgur.com/WmIPQb9.jpeg",
    },
    {
        "key": "tvn",
        "source_names": ["TVN"],
        "title": "Tvn",
        "cover": "https://i.imgur.com/RMpeMMr.jpeg",
    },
    {
        "key": "hits_movie",
        "source_names": ["HITS MOVIES", "HITS MOVIE"],
        "title": "Hits movie",
        "cover": "https://i.imgur.com/r6DenGu.jpeg",
    },
    {
        "key": "hits_now",
        "source_names": ["HITS NOW"],
        "title": "Hits now",
        "cover": "https://i.imgur.com/gTb87Wl.jpeg",
    },
    {
        "key": "hits",
        "source_names": ["HITS"],
        "title": "Hits",
        "cover": "https://i.imgur.com/nh9TviA.jpeg",
    },
    {
        "key": "kix",
        "source_names": ["KIX"],
        "title": "Kix",
        "cover": "https://i.imgur.com/qPQlhvQ.jpeg",
    },
]


# ============================================================
# FUNGSI DASAR
# ============================================================

def normalize_text(value):
    value = unicodedata.normalize("NFKC", value or "")
    value = value.replace("\ufe0f", "")
    return re.sub(r"[^a-z0-9]+", "", value.lower())


def fetch_text(url, label):
    print(f"\nMengambil source {label}:")
    print(url)

    response = requests.get(
        url,
        timeout=REQUEST_TIMEOUT,
        headers={"User-Agent": "CS-Playlist-Sync/2.0"},
    )
    response.raise_for_status()

    if not response.text.strip():
        raise RuntimeError(f"Source {label} kosong.")

    print(f"Source {label} berhasil diambil.")
    return response.text.lstrip("\ufeff")


FOOTER_REGEX = r'(?mi)^\s*#EXTM3U\s+billed-msg="[^"]+"\s*$'


def strip_footer(text):
    return re.sub(FOOTER_REGEX, "", text).strip()


def split_playlist(text):
    text = strip_footer(text).lstrip("\ufeff")
    match = re.search(r"(?m)^#EXTINF:", text)

    if not match:
        return text.strip(), []

    header = text[:match.start()].strip()
    chunks = re.split(
        r"(?m)(?=^#EXTINF:)",
        text[match.start():],
    )

    entries = [
        chunk.strip()
        for chunk in chunks
        if chunk.strip().startswith("#EXTINF:")
    ]

    return header, entries


def parse_display_title(entry):
    first_line = entry.splitlines()[0]

    if "," not in first_line:
        return ""

    return first_line.split(",", 1)[1].strip()


def get_group_titles(entry):
    first_line = entry.splitlines()[0]

    return re.findall(
        r'group-title\s*=\s*"([^"]*)"',
        first_line,
        flags=re.IGNORECASE,
    )


def group_has(entry, target):
    target = target.strip().upper()

    for group in get_group_titles(entry):
        parts = [part.strip().upper() for part in group.split(";")]

        if target in parts:
            return True

    return False


def entry_has_any_group(entry, targets):
    targets = {item.upper() for item in targets}

    for group in get_group_titles(entry):
        parts = {part.strip().upper() for part in group.split(";")}

        if parts.intersection(targets):
            return True

    return False


def make_output_entry(entry, category, title, cover):
    lines = entry.splitlines()
    first = lines[0]
    head = first.partition(",")[0]

    head = re.sub(
        r'\s+tvg-logo\s*=\s*"[^"]*"',
        "",
        head,
        flags=re.IGNORECASE,
    )

    head = re.sub(
        r'\s+group-title\s*=\s*"[^"]*"',
        "",
        head,
        flags=re.IGNORECASE,
    )

    logo_attribute = f' tvg-logo="{cover}"' if cover else ""

    new_first = (
        head.rstrip()
        + logo_attribute
        + f' group-title="{category}",{title}'
    )

    return "\n".join([new_first] + lines[1:])


# ============================================================
# EKSTRAK 5 CHANNEL NASIONAL DARI XAFFIN
# ============================================================

def extract_nasional_xaffin(source_text):
    _header, entries = split_playlist(source_text)

    selected = []
    found = set()

    for entry in entries:
        source_title = parse_display_title(entry)
        normalized_title = normalize_text(source_title)

        if not source_title or not group_has(entry, "NASIONAL"):
            continue

        for item in NASIONAL_XAFFIN_CHANNELS:
            key = item["key"]

            if key in found:
                continue

            matched = any(
                normalize_text(alias) in normalized_title
                for alias in item["aliases"]
            )

            if matched:
                selected.append(
                    make_output_entry(
                        entry,
                        item["group"],
                        item["title"],
                        item["cover"],
                    )
                )

                found.add(key)
                print(f"NASIONAL Xaffin ditemukan: {item['title']}")
                break

    missing = [
        item["title"]
        for item in NASIONAL_XAFFIN_CHANNELS
        if item["key"] not in found
    ]

    if missing:
        raise RuntimeError(
            "Channel NASIONAL Xaffin tidak ditemukan: "
            + ", ".join(missing)
            + ". Update dibatalkan."
        )

    return selected


# ============================================================
# EKSTRAK NASIONAL DARI SOURCE LAMA
# 5 CHANNEL YANG DIPINDAHKAN TIDAK DIAMBIL LAGI
# ============================================================

def extract_nasional(source_text):
    _header, entries = split_playlist(source_text)

    selected = []

    moved_aliases = [
        normalize_text(alias)
        for item in NASIONAL_XAFFIN_CHANNELS
        for alias in item["aliases"]
    ]

    for entry in entries:
        if not group_has(entry, "NASIONAL"):
            continue

        channel_name = parse_display_title(entry)

        if not channel_name:
            continue

        normalized_title = normalize_text(channel_name)

        if any(alias in normalized_title for alias in moved_aliases):
            continue

        normalized_cover_name = re.sub(
            r"\s+",
            " ",
            channel_name.strip(),
        ).upper()

        cover = CUSTOM_COVERS.get(normalized_cover_name, "")

        selected.append(
            make_output_entry(
                entry,
                "NASIONAL",
                channel_name,
                cover,
            )
        )

    if not selected:
        raise RuntimeError(
            "Tidak ada channel NASIONAL dari source lama."
        )

    print(f"NASIONAL dari source lama: {len(selected)}")
    return selected


# ============================================================
# EKSTRAK OLAHRAGA DAN FILM
# ============================================================

def extract_mapped_channels(
    source_text,
    mapping,
    category,
    required_group,
):
    _header, entries = split_playlist(source_text)

    selected = []
    found = set()

    source_lookup = {
        item["key"]: [
            normalize_text(name)
            for name in item["source_names"]
        ]
        for item in mapping
    }

    ordered_mapping = sorted(
        mapping,
        key=lambda item: max(
            len(normalize_text(name))
            for name in item["source_names"]
        ),
        reverse=True,
    )

    for entry in entries:
        source_title = parse_display_title(entry)
        normalized_title = normalize_text(source_title)

        if not source_title or not group_has(entry, required_group):
            continue

        for item in ordered_mapping:
            key = item["key"]

            if key in found:
                continue

            if any(
                normalized_title.startswith(alias)
                for alias in source_lookup[key]
            ):
                selected.append(
                    make_output_entry(
                        entry,
                        category,
                        item["title"],
                        item["cover"],
                    )
                )

                found.add(key)
                print(f"{category} ditemukan: {item['title']}")
                break

    missing = [
        item["title"]
        for item in mapping
        if item["key"] not in found
    ]

    if missing:
        raise RuntimeError(
            f"Channel {category} tidak ditemukan: "
            + ", ".join(missing)
            + ". Update dibatalkan."
        )

    return selected


# ============================================================
# EXPIRED DAN FOOTER
# ============================================================

ID_MONTHS = {
    "JANUARI": 1,
    "FEBRUARI": 2,
    "MARET": 3,
    "APRIL": 4,
    "MEI": 5,
    "JUNI": 6,
    "JULI": 7,
    "AGUSTUS": 8,
    "SEPTEMBER": 9,
    "OKTOBER": 10,
    "NOVEMBER": 11,
    "DESEMBER": 12,
}


def parse_date_from_name(name):
    pattern = (
        r"(\d{1,2})(JANUARI|FEBRUARI|MARET|APRIL|MEI|JUNI|"
        r"JULI|AGUSTUS|SEPTEMBER|OKTOBER|NOVEMBER|DESEMBER)(\d{4})"
    )

    match = re.search(pattern, name.upper())

    if not match:
        raise ValueError(f"Tanggal file tidak valid: {name}")

    return date(
        int(match.group(3)),
        ID_MONTHS[match.group(2)],
        int(match.group(1)),
    )


def is_expired():
    target = parse_date_from_name(
        f"{FILE_PREFIX}{FILE_DATE}-001"
    )

    cutoff = datetime(
        target.year,
        target.month,
        target.day,
        EXPIRE_HOUR_LOCAL,
        EXPIRE_MINUTE_LOCAL,
        tzinfo=JAKARTA_TZ,
    )

    now = datetime.now(JAKARTA_TZ)

    print(f"Expired : {cutoff.isoformat()}")
    print(f"Sekarang: {now.isoformat()}")

    return now >= cutoff


def add_footer(text, expired):
    body = strip_footer(text)

    footer = (
        EXPIRED_FOOTER
        if expired
        else ACTIVE_FOOTER
    )

    return (
        f'{body}\n\n'
        f'#EXTM3U billed-msg="{footer}"\n'
    )


def build_expired_nasional():
    return [
        '#EXTINF:-1 group-title="NASIONAL",'
        'Chat admin untuk memperpanjang masa aktif'
    ]


# ============================================================
# MERGE KATEGORI
# ============================================================

def merge_categories(destination_text, category_entries):
    header, old_entries = split_playlist(destination_text)

    result = []
    inserted = set()

    replace_groups = {
        "NASIONAL": {"NASIONAL"},
        "OLAHRAGA": {"OLAHRAGA", "OLAHRAGA POPULER"},
        "FILM": {"FILM"},
    }

    for old_entry in old_entries:
        matched_category = None

        for category, groups in replace_groups.items():
            if entry_has_any_group(old_entry, groups):
                matched_category = category
                break

        if matched_category:
            if matched_category not in inserted:
                result.extend(category_entries[matched_category])
                inserted.add(matched_category)

            continue

        result.append(old_entry)

    for category in ("NASIONAL", "OLAHRAGA", "FILM"):
        if category not in inserted:
            result.extend(category_entries[category])

    prefix = header if header else "#EXTM3U"

    return prefix + "\n\n" + "\n\n".join(result)


def merge_only_nasional(destination_text, nasional_entries):
    header, old_entries = split_playlist(destination_text)

    result = []
    inserted = False

    for entry in old_entries:
        if entry_has_any_group(entry, {"NASIONAL"}):
            if not inserted:
                result.extend(nasional_entries)
                inserted = True

            continue

        result.append(entry)

    if not inserted:
        result.extend(nasional_entries)

    prefix = header if header else "#EXTM3U"

    return prefix + "\n\n" + "\n\n".join(result)


# ============================================================
# UPDATE FILE GITHUB
# ============================================================

def generate_target_files():
    return [
        f"{FILE_PREFIX}{FILE_DATE}-{number:03d}"
        for number in range(1, FILE_COUNT + 1)
    ]


def update_one_file(repo, path, category_entries, expired):
    print(f"\nMemproses {path}")

    if expired:
        category_entries = dict(category_entries)
        category_entries["NASIONAL"] = build_expired_nasional()

    try:
        file_obj = repo.get_contents(
            path,
            ref=GIT_BRANCH,
        )

        old_text = file_obj.decoded_content.decode("utf-8-sig")

        if expired:
            merged = merge_only_nasional(
                old_text,
                category_entries["NASIONAL"],
            )
        else:
            merged = merge_categories(
                old_text,
                category_entries,
            )

        new_text = add_footer(merged, expired)

        if old_text.strip() == new_text.strip():
            print("Tidak ada perubahan.")
            return "unchanged"

        repo.update_file(
            path=file_obj.path,
            message=COMMIT_MSG,
            content=new_text,
            sha=file_obj.sha,
            branch=GIT_BRANCH,
        )

        print("File diperbarui.")
        return "updated"

    except GithubException as exc:
        if getattr(exc, "status", None) != 404:
            raise

        if expired:
            new_body = (
                "#EXTM3U\n\n"
                + "\n\n".join(build_expired_nasional())
            )
        else:
            all_entries = []

            for category in ("NASIONAL", "OLAHRAGA", "FILM"):
                all_entries.extend(category_entries[category])

            new_body = (
                "#EXTM3U\n\n"
                + "\n\n".join(all_entries)
            )

        repo.create_file(
            path=path,
            message=COMMIT_MSG,
            content=add_footer(new_body, expired),
            branch=GIT_BRANCH,
        )

        print("File baru dibuat.")
        return "created"


# ============================================================
# MAIN
# ============================================================

def main():
    if not GITHUB_TOKEN:
        raise RuntimeError(
            "GITHUB_PAT tidak ditemukan. Periksa env GitHub Actions."
        )

    github = Github(GITHUB_TOKEN)
    repo = github.get_repo(DEST_REPO)

    print("=" * 60)
    print("CS PLAYLIST AUTO SYNC - FINAL")
    print("=" * 60)

    expired = is_expired()

    if expired:
        print("Masa aktif habis. Hanya NASIONAL yang diganti.")

        category_entries = {
            "NASIONAL": build_expired_nasional(),
            "OLAHRAGA": [],
            "FILM": [],
        }

    else:
        # Ambil dan validasi semua source sebelum mengubah file tujuan.
        nasional_source = fetch_text(
            SOURCE_NASIONAL_URL,
            "NASIONAL",
        )

        xaffin_source = fetch_text(
            SOURCE_XAFFIN_URL,
            "Xaffin",
        )

        nasional_lama = extract_nasional(nasional_source)

        nasional_xaffin = extract_nasional_xaffin(
            xaffin_source
        )

        nasional_entries = nasional_lama + nasional_xaffin

        olahraga_entries = extract_mapped_channels(
            xaffin_source,
            SPORT_CHANNELS,
            "OLAHRAGA",
            "OLAHRAGA POPULER",
        )

        film_entries = extract_mapped_channels(
            xaffin_source,
            FILM_CHANNELS,
            "FILM",
            "FILM",
        )

        category_entries = {
            "NASIONAL": nasional_entries,
            "OLAHRAGA": olahraga_entries,
            "FILM": film_entries,
        }

        print("\n========== RINGKASAN SOURCE ==========")
        print(f"NASIONAL source lama : {len(nasional_lama)}")
        print(f"NASIONAL dari Xaffin : {len(nasional_xaffin)}")
        print(f"TOTAL NASIONAL       : {len(nasional_entries)}")
        print(f"OLAHRAGA             : {len(olahraga_entries)}")
        print(f"FILM                 : {len(film_entries)}")
        print("======================================")

    totals = {
        "updated": 0,
        "created": 0,
        "unchanged": 0,
        "failed": 0,
    }

    targets = generate_target_files()

    for index, path in enumerate(targets, start=1):
        print(f"\n========== FILE {index}/{len(targets)} ==========")

        try:
            status = update_one_file(
                repo,
                path,
                category_entries,
                expired,
            )

            totals[status] += 1

        except Exception as exc:
            totals["failed"] += 1
            print(f"Gagal {path}: {exc}")

        if index < len(targets):
            time.sleep(SLEEP_BETWEEN_COMMITS_SEC)

    print("\n========== LAPORAN AKHIR ==========")
    print(f"Total file : {len(targets)}")
    print(f"Updated    : {totals['updated']}")
    print(f"Created    : {totals['created']}")
    print(f"Unchanged  : {totals['unchanged']}")
    print(f"Failed     : {totals['failed']}")

    if totals["failed"]:
        raise RuntimeError(
            f"{totals['failed']} file gagal. Periksa log Actions."
        )


if __name__ == "__main__":
    main()
