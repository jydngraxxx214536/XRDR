
import os
import re
import time as pytime
import requests
from datetime import datetime, date, timedelta, timezone
from github import Github, GithubException

# ==================================================
# KONFIGURASI UTAMA
# ==================================================

GITHUB_TOKEN = os.getenv("GITHUB_PAT")

# SOURCE PLAYLIST
SOURCE_URL = (
    "https://raw.githubusercontent.com/"
    "luthfikenteng/Ina/refs/heads/main/konsumen"
)

# REPOSITORY TUJUAN
DEST_REPO = "jydngraxxx214536/XRDR"
GIT_BRANCH = "main"

COMMIT_MSG = "Auto update: Sync NASIONAL playlist"
SLEEP_BETWEEN_COMMITS_SEC = 0.7

# TANGGAL EXPIRED (WIB)
EXPIRE_HOUR_LOCAL = 13
EXPIRE_MINUTE_LOCAL = 0

# MARKER GLOBAL
SYNC_DISABLED_MARKER = ".SYNC_DISABLED"
HONOR_MARKER_EVEN_BEFORE_EXPIRY = False

# GENERATE FILE
FILE_PREFIX = "CS"
FILE_DATE = "28NOVEMBER2027"
FILE_COUNT = 100

# FOOTER
ACTIVE_FOOTER = "CS281127"
EXPIRED_FOOTER = "Chat admin untuk memperpanjang masa aktif"

# ==================================================
# TIMEZONE WIB
# ==================================================

JAKARTA_TZ = timezone(timedelta(hours=7))


def now_jakarta():
    return datetime.now(tz=JAKARTA_TZ)


def expiry_cutoff(dt: date):
    return datetime(
        dt.year,
        dt.month,
        dt.day,
        EXPIRE_HOUR_LOCAL,
        EXPIRE_MINUTE_LOCAL,
        tzinfo=JAKARTA_TZ
    )


# ==================================================
# PARSER TANGGAL FILE
# ==================================================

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


def parse_date_from_name(name: str):

    name = name.upper()

    pattern = (
        r'(\d{1,2})'
        r'(JANUARI|FEBRUARI|MARET|APRIL|MEI|JUNI|JULI|'
        r'AGUSTUS|SEPTEMBER|OKTOBER|NOVEMBER|DESEMBER)'
        r'(\d{4})'
    )

    match = re.search(pattern, name)

    if not match:
        return None

    try:
        day = int(match.group(1))
        month = ID_MONTHS[match.group(2)]
        year = int(match.group(3))

        return date(year, month, day)

    except ValueError:
        return None


def is_expired_by_name(name: str) -> bool:

    file_date = parse_date_from_name(name)

    if not file_date:
        print(f"⚠️ Tanggal tidak ditemukan: {name}")
        return False

    cutoff = expiry_cutoff(file_date)
    now = now_jakarta()

    print(f"📅 Tanggal file : {file_date}")
    print(f"⏰ Expired      : {cutoff.isoformat()}")
    print(f"🕒 Sekarang     : {now.isoformat()}")

    return now >= cutoff


# ==================================================
# FOOTER
# ==================================================

FOOTER_REGEX = (
    r'(?mi)^\s*#EXTM3U\s+billed-msg="[^"]+"\s*$'
)


def strip_footer(text: str) -> str:

    return re.sub(FOOTER_REGEX, '', text).strip()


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
        f"{cleaned}\n\n"
        f"{generate_footer(dest_file_path, expired)}\n"
    )


# ==================================================
# PARSER PLAYLIST M3U
# ==================================================

def split_playlist(text: str):

    text = strip_footer(text)
    text = text.lstrip("\ufeff")

    match = re.search(
        r'(?m)^#EXTINF:',
        text
    )

    if not match:
        return text.strip(), []

    header = text[:match.start()].strip()

    entries = re.split(
        r'(?m)(?=^#EXTINF:)',
        text[match.start():]
    )

    entries = [
        item.strip()
        for item in entries
        if item.strip().startswith("#EXTINF:")
    ]

    return header, entries


# ==================================================
# AMBIL HANYA KATEGORI NASIONAL
# ==================================================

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


# ==================================================
# MERGE NASIONAL
# KATEGORI LAIN TIDAK DIUBAH
# ==================================================

def merge_nasional(destination: str, source: str):

    header, destination_entries = split_playlist(
        destination
    )

    source_entries = extract_nasional(source)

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

        # Kategori selain NASIONAL dipertahankan.
        result.append(entry)

    # Jika belum ada kategori NASIONAL,
    # tambahkan kategori dari source.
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


# ==================================================
# PESAN KETIKA EXPIRED
# ==================================================

def build_expired_playlist_block():

    return (
        '#EXTINF:-1 group-title="NASIONAL",'
        'Chat admin untuk memperpanjang masa aktif'
    )


# ==================================================
# AMBIL SOURCE
# ==================================================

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

        print("✅ Source berhasil diambil.")

        return response.text

    except requests.exceptions.RequestException as e:

        print(f"❌ Gagal mengambil source: {e}")

        return None


# ==================================================
# GITHUB MARKER
# ==================================================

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


# ==================================================
# GENERATE TARGET FILE
# ==================================================

def generate_target_files():

    return [
        f"{FILE_PREFIX}{FILE_DATE}-{i:03d}"
        for i in range(1, FILE_COUNT + 1)
    ]


# ==================================================
# UPDATE SINGLE FILE
# ==================================================

def update_single_file(
    repo,
    dest_file_path: str,
    source_content: str,
    force_expired=None
):

    expired_now = (
        is_expired_by_name(dest_file_path)
        if force_expired is None
        else force_expired
    )

    print(
        f"\n🟦 Memproses: {dest_file_path}"
    )

    print(
        f"📌 Status: {'EXPIRED' if expired_now else 'AKTIF'}"
    )

    # Tentukan konten NASIONAL
    if expired_now:

        nasional_content = build_expired_playlist_block()

    else:

        nasional_content = source_content

    try:

        # Cek file tujuan
        contents = repo.get_contents(
            dest_file_path,
            ref=GIT_BRANCH
        )

        old_text = contents.decoded_content.decode(
            "utf-8-sig"
        )

        # Merge hanya kategori NASIONAL
        new_body = merge_nasional(
            old_text,
            nasional_content
        )

        # Tambahkan footer sesuai status
        new_content = add_footer(
            new_body,
            dest_file_path,
            expired_now
        )

        # Bandingkan seluruh konten termasuk footer
        if old_text.strip() == new_content.strip():

            print("➡️ Tidak ada perubahan. Skip.")

            return

        print("✏️ Memperbarui file...")

        repo.update_file(
            path=contents.path,
            message=COMMIT_MSG,
            content=new_content,
            sha=contents.sha,
            branch=GIT_BRANCH
        )

        print("✅ File berhasil diperbarui!")

    except GithubException as e:

        if getattr(e, "status", None) == 404:

            print("🆕 File belum ada. Membuat file baru...")

            # File baru berisi header + NASIONAL saja.
            new_body = (
                "#EXTM3U\n\n"
                + nasional_content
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

            print("✅ File baru berhasil dibuat!")

        else:

            print(f"❌ GitHub API Error: {e}")

    except Exception as e:

        print(f"❌ Error tidak terduga: {e}")


# ==================================================
# MAIN
# ==================================================

def main():

    if not GITHUB_TOKEN:

        print(
            "❌ GITHUB_PAT belum diatur di environment."
        )

        return

    try:

        # Koneksi GitHub
        g = Github(GITHUB_TOKEN)

        repo = g.get_repo(DEST_REPO)

        print("=" * 55)
        print("       CS NASIONAL PLAYLIST AUTO SYNC")
        print("=" * 55)

        print(f"📂 Repository : {DEST_REPO}")
        print(f"🌿 Branch     : {GIT_BRANCH}")
        print(f"🌐 Source     : {SOURCE_URL}")

        # Generate target files
        target_files = generate_target_files()

        print(
            f"\n📁 Total file target: {len(target_files)}"
        )

        print(
            f"📅 Tanggal file: {FILE_DATE}"
        )

        print(
            f"📄 File pertama: {target_files[0]}"
        )

        print(
            f"📄 File terakhir: {target_files[-1]}"
        )

        # Cek expired berdasarkan tanggal file
        expired_status = is_expired_by_name(
            target_files[0]
        )

        # Cek marker global jika diaktifkan
        if (
            HONOR_MARKER_EVEN_BEFORE_EXPIRY
            and repo_has_marker(repo)
        ):

            print(
                "\n⛔ Marker ditemukan. Semua file dibuat expired."
            )

            force_expired = True
            base_content = ""

        elif expired_status:

            print(
                "\n⛔ Masa berlaku sudah habis."
            )

            force_expired = True
            base_content = ""

        else:

            # Ambil source hanya jika masih aktif.
            src = get_source_content()

            if src is None:

                print(
                    "❌ Source gagal diambil. "
                    "Semua proses dibatalkan."
                )

                return

            # Validasi NASIONAL
            nasional_entries = extract_nasional(src)

            if not nasional_entries:

                print(
                    "❌ Kategori NASIONAL tidak ditemukan."
                )

                print(
                    "⛔ Update dibatalkan demi keamanan playlist."
                )

                return

            print(
                f"\n✅ Channel NASIONAL ditemukan: "
                f"{len(nasional_entries)}"
            )

            base_content = "\n\n".join(
                nasional_entries
            )

            force_expired = False

        # Proses seluruh file
        success_count = 0

        for idx, dest_file_path in enumerate(
            target_files,
            start=1
        ):

            print(
                f"\n{'=' * 55}"
            )

            print(
                f"PROSES {idx}/{len(target_files)}"
            )

            update_single_file(
                repo=repo,
                dest_file_path=dest_file_path,
                source_content=base_content,
                force_expired=force_expired
            )

            success_count += 1

            pytime.sleep(
                SLEEP_BETWEEN_COMMITS_SEC
            )

        print("\n" + "=" * 55)

        print("🎯 PROSES SELESAI!")

        print(
            f"📁 Total diproses: {success_count}"
        )

        print(
            f"📂 Repository: {DEST_REPO}"
        )

        print(
            f"📌 Status: {'EXPIRED' if force_expired else 'AKTIF'}"
        )

        print("=" * 55)

    except GithubException as e:

        print(
            f"❌ GitHub Error: {e}"
        )

    except Exception as e:

        print(
            f"❌ Error utama: {e}"
        )


# ==================================================
# RUN
# ==================================================

if __name__ == "__main__":
    main()
