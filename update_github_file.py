
import os
import re
import time as pytime
import requests

from datetime import datetime, date, timedelta, timezone
from github import Github, GithubException


# ============================================================
# 1. KONFIGURASI UTAMA
# ============================================================

GITHUB_TOKEN = os.getenv("GITHUB_PAT")

SOURCE_URL = (
    "https://raw.githubusercontent.com/"
    "luthfikenteng/Ina/refs/heads/main/konsumen"
)

DEST_REPO = "jydngraxxx214536/XRDR"
GIT_BRANCH = "main"

COMMIT_MSG = "Auto update: NASIONAL + Custom Cover"
SLEEP_BETWEEN_COMMITS_SEC = 0.7

# ============================================================
# 2. KONFIGURASI FILE
# ============================================================

FILE_PREFIX = "CS"
FILE_DATE = "28NOVEMBER2027"
FILE_COUNT = 100

# ============================================================
# 3. KONFIGURASI EXPIRED WIB
# ============================================================

JAKARTA_TZ = timezone(timedelta(hours=7))

EXPIRE_HOUR_LOCAL = 13
EXPIRE_MINUTE_LOCAL = 0

ACTIVE_FOOTER = "CS281127"

EXPIRED_FOOTER = (
    "Chat admin untuk memperpanjang masa aktif"
)

SYNC_DISABLED_MARKER = ".SYNC_DISABLED"

HONOR_MARKER_EVEN_BEFORE_EXPIRY = False


# ============================================================
# 4. DATABASE CUSTOM COVER
# Diambil dari CSV milik kamu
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

    # CSV memang tidak menyediakan cover:
    "TV KESEHATAN": "",
    "UGTV": "",
    "KTV": "",
}


# ============================================================
# 5. NORMALISASI NAMA CHANNEL
# ============================================================

def normalize_name(name: str) -> str:

    name = name.strip()

    name = re.sub(
        r"\s+",
        " ",
        name
    )

    return name.upper()


COVER_DATABASE = {
    normalize_name(name): url
    for name, url in CUSTOM_COVERS.items()
}


def get_custom_cover(channel_name: str):

    return COVER_DATABASE.get(
        normalize_name(channel_name),
        ""
    )


# ============================================================
# 6. TANGGAL DAN EXPIRED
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
    "DESEMBER": 12
}


def now_jakarta():

    return datetime.now(
        tz=JAKARTA_TZ
    )


def parse_date_from_name(name: str):

    name = name.upper()

    pattern = (
        r"(\d{1,2})"
        r"(JANUARI|FEBRUARI|MARET|APRIL|MEI|JUNI|JULI|"
        r"AGUSTUS|SEPTEMBER|OKTOBER|NOVEMBER|DESEMBER)"
        r"(\d{4})"
    )

    match = re.search(pattern, name)

    if not match:
        return None

    try:

        day = int(match.group(1))
        month = ID_MONTHS[match.group(2)]
        year = int(match.group(3))

        return date(
            year,
            month,
            day
        )

    except ValueError:

        return None


def expiry_cutoff(dt: date):

    return datetime(
        dt.year,
        dt.month,
        dt.day,
        EXPIRE_HOUR_LOCAL,
        EXPIRE_MINUTE_LOCAL,
        tzinfo=JAKARTA_TZ
    )


def is_expired_by_name(name: str):

    file_date = parse_date_from_name(name)

    if not file_date:

        print(
            f"⚠️ Tanggal tidak ditemukan: {name}"
        )

        raise ValueError(
            f"Tanggal file tidak valid: {name}"
        )

    cutoff = expiry_cutoff(file_date)
    now = now_jakarta()

    print(f"📅 Tanggal file : {file_date}")
    print(f"⏰ Expired      : {cutoff.isoformat()}")
    print(f"🕒 Sekarang     : {now.isoformat()}")

    return now >= cutoff


# ============================================================
# 7. FOOTER
# ============================================================

FOOTER_REGEX = (
    r'(?mi)^\s*#EXTM3U\s+billed-msg="[^"]+"\s*$'
)


def strip_footer(text: str):

    return re.sub(
        FOOTER_REGEX,
        "",
        text
    ).strip()


def generate_footer(dest_file_path: str, expired: bool):

    if expired:

        return (
            f'#EXTM3U billed-msg="{EXPIRED_FOOTER}"'
        )

    return (
        f'#EXTM3U billed-msg="{ACTIVE_FOOTER}"'
    )


def add_footer(
    text: str,
    dest_file_path: str,
    expired: bool
):

    cleaned = strip_footer(text)

    return (
        cleaned
        + "\n\n"
        + generate_footer(
            dest_file_path,
            expired
        )
        + "\n"
    )


# ============================================================
# 8. PARSER PLAYLIST M3U
# ============================================================

def split_playlist(text: str):

    text = strip_footer(text)

    text = text.lstrip("\ufeff")

    match = re.search(
        r"(?m)^#EXTINF:",
        text
    )

    if not match:

        return text.strip(), []

    header = text[:match.start()].strip()

    entries = re.split(
        r"(?m)(?=^#EXTINF:)",
        text[match.start():]
    )

    entries = [
        item.strip()
        for item in entries
        if item.strip().startswith("#EXTINF:")
    ]

    return header, entries


# ============================================================
# 9. MENGAMBIL NAMA CHANNEL
# ============================================================

def get_channel_name(entry: str):

    first_line = entry.splitlines()[0]

    if "," not in first_line:

        return ""

    return first_line.split(
        ",",
        1
    )[1].strip()


# ============================================================
# 10. FILTER KATEGORI NASIONAL
# ============================================================

def extract_nasional(text: str):

    _, entries = split_playlist(text)

    nasional = []

    for entry in entries:

        match = re.search(
            r'group-title="([^"]+)"',
            entry,
            re.IGNORECASE
        )

        if (
            match
            and match.group(1).strip().upper() == "NASIONAL"
        ):

            nasional.append(entry)

    return nasional


# ============================================================
# 11. PASANG CUSTOM COVER
# ============================================================

def apply_custom_covers(entries):

    result = []

    matched_count = 0
    no_cover_count = 0
    unknown_count = 0

    for entry in entries:

        channel_name = get_channel_name(entry)

        if not channel_name:

            print(
                "⚠️ Nama channel kosong, entri dilewati."
            )

            continue

        normalized = normalize_name(channel_name)

        # Hapus tvg-logo asli dari source.
        entry = re.sub(
            r'\s+tvg-logo\s*=\s*"[^"]*"',
            "",
            entry,
            flags=re.IGNORECASE
        )

        # Ambil cover dari database pribadi.
        if normalized in COVER_DATABASE:

            cover_url = get_custom_cover(channel_name)

            if cover_url:

                def insert_logo(match):

                    return (
                        match.group(1)
                        + ' tvg-logo="'
                        + cover_url
                        + '"'
                        + ","
                    )

                entry = re.sub(
                    r"^(#EXTINF:[^,]*),",
                    insert_logo,
                    entry,
                    count=1
                )

                matched_count += 1

                print(
                    f"🖼️ CUSTOM COVER: {channel_name}"
                )

            else:

                no_cover_count += 1

                print(
                    f"⬜ TANPA COVER: {channel_name}"
                )

        else:

            unknown_count += 1

            print(
                f"❔ COVER TIDAK TERDAFTAR: {channel_name}"
            )

        result.append(entry)

    print("\n========== COVER REPORT ==========")

    print(
        f"✅ Cover terpasang : {matched_count}"
    )

    print(
        f"⬜ Tanpa cover      : {no_cover_count}"
    )

    print(
        f"❔ Tidak terdaftar  : {unknown_count}"
    )

    print("==================================\n")

    return result


# ============================================================
# 12. MERGE NASIONAL
# KATEGORI LAIN TETAP DIPERTAHANKAN
# ============================================================

def merge_nasional(destination: str, source_entries):

    header, destination_entries = split_playlist(
        destination
    )

    result = []

    replaced = False

    for entry in destination_entries:

        match = re.search(
            r'group-title="([^"]+)"',
            entry,
            re.IGNORECASE
        )

        is_nasional = (
            match
            and match.group(1).strip().upper() == "NASIONAL"
        )

        if is_nasional:

            if not replaced:

                result.extend(source_entries)

                replaced = True

            continue

        # Kategori lain tidak disentuh.
        result.append(entry)

    # Jika kategori NASIONAL belum tersedia,
    # tambahkan kategori baru.
    if not replaced:

        result.extend(source_entries)

    if header:

        return (
            header
            + "\n\n"
            + "\n\n".join(result)
        )

    return (
        "#EXTM3U\n\n"
        + "\n\n".join(result)
    )


# ============================================================
# 13. PESAN EXPIRED
# ============================================================

def build_expired_playlist_block():

    return (
        '#EXTINF:-1 group-title="NASIONAL",'
        'Chat admin untuk memperpanjang masa aktif'
    )


# ============================================================
# 14. AMBIL SOURCE
# ============================================================

def get_source_content():

    try:

        print(
            f"\n🌐 Mengambil source:\n{SOURCE_URL}"
        )

        headers = {
            "User-Agent": "CS-NASIONAL-Sync/1.0"
        }

        response = requests.get(
            SOURCE_URL,
            timeout=30,
            headers=headers
        )

        response.raise_for_status()

        print(
            "✅ Source berhasil diambil."
        )

        return response.text

    except requests.exceptions.RequestException as e:

        print(
            f"❌ Gagal mengambil source: {e}"
        )

        return None


# ============================================================
# 15. GITHUB MARKER
# ============================================================

def repo_has_marker(repo):

    try:

        repo.get_contents(
            SYNC_DISABLED_MARKER,
            ref=GIT_BRANCH
        )

        return True

    except GithubException as e:

        if getattr(e, "status", None) == 404:

            return False

        raise


# ============================================================
# 16. GENERATE NAMA FILE
# ============================================================

def generate_target_files():

    return [
        f"{FILE_PREFIX}{FILE_DATE}-{i:03d}"
        for i in range(
            1,
            FILE_COUNT + 1
        )
    ]


# ============================================================
# 17. UPDATE SINGLE FILE
# ============================================================

def update_single_file(
    repo,
    dest_file_path: str,
    source_entries,
    force_expired=False
):

    expired_now = force_expired

    print(
        f"\n🟦 Memproses: {dest_file_path}"
    )

    print(
        f"📌 Status: {'EXPIRED' if expired_now else 'AKTIF'}"
    )

    if expired_now:

        nasional_entries = [
            build_expired_playlist_block()
        ]

    else:

        nasional_entries = source_entries

    try:

        contents = repo.get_contents(
            dest_file_path,
            ref=GIT_BRANCH
        )

        old_text = contents.decoded_content.decode(
            "utf-8-sig"
        )

        new_body = merge_nasional(
            old_text,
            nasional_entries
        )

        new_content = add_footer(
            new_body,
            dest_file_path,
            expired_now
        )

        if old_text.strip() == new_content.strip():

            print(
                "➡️ Tidak ada perubahan. Skip commit."
            )

            return "unchanged"

        print(
            "✏️ Ada perubahan. Memperbarui file..."
        )

        repo.update_file(
            path=contents.path,
            message=COMMIT_MSG,
            content=new_content,
            sha=contents.sha,
            branch=GIT_BRANCH
        )

        print(
            "✅ File berhasil diperbarui!"
        )

        return "updated"

    except GithubException as e:

        if getattr(e, "status", None) == 404:

            print(
                "🆕 File belum ada. Membuat file baru..."
            )

            new_body = (
                "#EXTM3U\n\n"
                + "\n\n".join(nasional_entries)
            )

            new_content = add_footer(
                new_body,
                dest_file_path,
                expired_now
            )

            repo.create_file(
                path=dest_file_path,
                message=COMMIT_MSG,
                content=new_content,
                branch=GIT_BRANCH
            )

            print(
                "✅ File baru berhasil dibuat!"
            )

            return "created"

        print(
            f"❌ GitHub API Error: {e}"
        )

        return "failed"

    except Exception as e:

        print(
            f"❌ Error: {e}"
        )

        return "failed"


# ============================================================
# 18. MAIN
# ============================================================

def main():

    if not GITHUB_TOKEN:

        print(
            "❌ GITHUB_PAT belum diatur."
        )

        return

    try:

        print("\n" + "=" * 55)

        print(
            "       CS NASIONAL CUSTOM COVER SYNC"
        )

        print("=" * 55)

        # Koneksi GitHub
        g = Github(GITHUB_TOKEN)

        repo = g.get_repo(DEST_REPO)

        print(
            f"\n📂 Repository : {DEST_REPO}"
        )

        print(
            f"🌿 Branch     : {GIT_BRANCH}"
        )

        print(
            f"🌐 Source     : {SOURCE_URL}"
        )

        # Generate target file
        target_files = generate_target_files()

        print(
            f"\n📁 Total file : {len(target_files)}"
        )

        print(
            f"📄 Pertama    : {target_files[0]}"
        )

        print(
            f"📄 Terakhir   : {target_files[-1]}"
        )

        # Tentukan status expired.
        # Semua file memiliki tanggal yang sama.
        expired = is_expired_by_name(
            target_files[0]
        )

        # Cek marker
        if (
            HONOR_MARKER_EVEN_BEFORE_EXPIRY
            and repo_has_marker(repo)
        ):

            print(
                "\n⛔ Marker ditemukan. Semua file expired."
            )

            expired = True

        # Ambil source hanya jika belum expired.
        if not expired:

            src = get_source_content()

            if src is None:

                print(
                    "❌ Source gagal diambil. Proses dibatalkan."
                )

                return

            # Filter hanya NASIONAL.
            nasional_entries = extract_nasional(
                src
            )

            if not nasional_entries:

                print(
                    "❌ Kategori NASIONAL tidak ditemukan."
                )

                print(
                    "⛔ Semua update dibatalkan."
                )

                return

            print(
                f"\n✅ Channel NASIONAL: {len(nasional_entries)}"
            )

            # Terapkan cover pribadi.
            nasional_entries = apply_custom_covers(
                nasional_entries
            )

            if not nasional_entries:

                print(
                    "❌ Tidak ada entri NASIONAL valid."
                )

                return

        else:

            print(
                "\n⛔ Masa berlaku habis."
            )

            print(
                "📩 Mengganti NASIONAL dengan pesan perpanjangan."
            )

            nasional_entries = []

        # Proses semua file
        updated = 0
        created = 0
        unchanged = 0
        failed = 0

        for idx, dest_file_path in enumerate(
            target_files,
            start=1
        ):

            print("\n" + "=" * 55)

            print(
                f"PROSES {idx}/{len(target_files)}"
            )

            status = update_single_file(
                repo=repo,
                dest_file_path=dest_file_path,
                source_entries=nasional_entries,
                force_expired=expired
            )

            if status == "updated":

                updated += 1

            elif status == "created":

                created += 1

            elif status == "unchanged":

                unchanged += 1

            else:

                failed += 1

            pytime.sleep(
                SLEEP_BETWEEN_COMMITS_SEC
            )

        # Laporan akhir
        print("\n" + "=" * 55)

        print(
            "             LAPORAN SELESAI"
        )

        print("=" * 55)

        print(
            f"📁 Total target : {len(target_files)}"
        )

        print(
            f"✏️ Updated      : {updated}"
        )

        print(
            f"🆕 Created      : {created}"
        )

        print(
            f"➡️ Unchanged    : {unchanged}"
        )

        print(
            f"❌ Failed       : {failed}"
        )

        print(
            f"📂 Repository   : {DEST_REPO}"
        )

        print(
            f"📌 Status       : {'EXPIRED' if expired else 'AKTIF'}"
        )

        print("=" * 55)

        print(
            "\n🎯 PROSES SELESAI!"
        )

    except GithubException as e:

        print(
            f"❌ GitHub Error: {e}"
        )

    except Exception as e:

        print(
            f"❌ Error utama: {e}"
        )


# ============================================================
# 19. RUN
# ============================================================

if __name__ == "__main__":

    main()
