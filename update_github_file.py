        result.extend(nasional_entries)

    prefix = header if header else "#EXTM3U"
    return prefix + "\n\n" + "\n\n".join(result)


# ============================================================
# MAIN
# ============================================================

def main():
    if not GITHUB_TOKEN:
        raise RuntimeError(
            "GITHUB_PAT tidak ditemukan. Periksa env pada GitHub Actions."
        )

    github = Github(GITHUB_TOKEN)
    repo = github.get_repo(DEST_REPO)

    print("=" * 65)
    print("       CS PLAYLIST AUTO SYNC - FINAL")
    print("=" * 65)
    print(f"Repository : {DEST_REPO}")
    print(f"Branch     : {GIT_BRANCH}")

    expired = is_expired()

    if (
        HONOR_MARKER_EVEN_BEFORE_EXPIRY
        and repo_has_marker(repo)
    ):
        print("⛔ Marker .SYNC_DISABLED ditemukan.")
        expired = True

    if expired:
        print(
            "⛔ Masa aktif habis. Hanya kategori NASIONAL yang "
            "diganti pesan perpanjangan; OLAHRAGA/FILM tidak diambil ulang."
        )
        category_entries = {
            "NASIONAL": build_expired_nasional(),
            "OLAHRAGA": [],
            "FILM": [],
        }
    else:
        # Ambil kedua source sebelum mulai mengubah file tujuan.
        # Jika salah satu source gagal / channel wajib tidak ditemukan,
        # proses berhenti agar tidak terjadi update setengah jadi.
        nasional_source = fetch_text(
            SOURCE_NASIONAL_URL, "source NASIONAL"
        )
        xaffin_source = fetch_text(
            SOURCE_XAFFIN_URL, "source Xaffin"
        )

        nasional_entries = extract_nasional(nasional_source)

        olahraga_entries = extract_mapped_channels(
            source_text=xaffin_source,
            mapping=SPORT_CHANNELS,
            category="OLAHRAGA",
            required_group="OLAHRAGA POPULER",
        )

        film_entries = extract_mapped_channels(
            source_text=xaffin_source,
            mapping=FILM_CHANNELS,
            category="FILM",
            required_group="FILM",
        )

        category_entries = {
            "NASIONAL": nasional_entries,
            "OLAHRAGA": olahraga_entries,
            "FILM": film_entries,
        }

        print("\n========== RINGKASAN SOURCE ==========")
        print(f"NASIONAL  : {len(nasional_entries)} channel")
        print(f"OLAHRAGA  : {len(olahraga_entries)} channel")
        print(f"FILM      : {len(film_entries)} channel")
        print("======================================")

    totals = {"updated": 0, "created": 0, "unchanged": 0, "failed": 0}
    targets = generate_target_files()

    for index, path in enumerate(targets, start=1):
        print(f"\n========== FILE {index}/{len(targets)} ==========")
        try:
            status = update_one_file(
                repo=repo,
                path=path,
                category_entries=category_entries,
                expired=expired,
            )
            totals[status] += 1
        except Exception as exc:
            totals["failed"] += 1
            print(f"❌ Gagal {path}: {exc}")

        if index < len(targets):
            time.sleep(SLEEP_BETWEEN_COMMITS_SEC)

    print("\n" + "=" * 65)
    print("                 LAPORAN AKHIR")
    print("=" * 65)
    print(f"Total file : {len(targets)}")
    print(f"Updated    : {totals['updated']}")
    print(f"Created    : {totals['created']}")
    print(f"Unchanged  : {totals['unchanged']}")
    print(f"Failed     : {totals['failed']}")
    print("=" * 65)

    if totals["failed"]:
        raise RuntimeError(
            f"{totals['failed']} file gagal diproses. Periksa log Actions."
        )


if __name__ == "__main__":
    main()
