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

# URL Xaffin sudah diperbaiki: nama file persis "ร่ำรวย"
SOURCE_XAFFIN_URL = (
    "https://raw.githubusercontent.com/Xaffin/-/refs/heads/main/"
    "%E0%B8%A3%E0%B9%88%E0%B8%B3%E0%B8%A3%E0%B8%A7%E0%B8%A2"
)

FILE_PREFIX = "CS"
FILE_DATE = "28NOVEMBER2027"
FILE_COUNT = 100

COMMIT_MSG = "Auto sync NASIONAL, OLAHRAGA, FILM + custom covers"
SLEEP_BETWEEN_COMMITS_SEC = 0.7
REQUEST_TIMEOUT = 45

JAKARTA_TZ = timezone(timedelta(hours=7))
EXPIRE_HOUR_LOCAL = 13
EXPIRE_MINUTE_LOCAL = 0

ACTIVE_FOOTER = "CS281127"
EXPIRED_FOOTER = "Chat admin untuk memperpanjang masa aktif"

SYNC_DISABLED_MARKER = ".SYNC_DISABLED"
HONOR_MARKER_EVEN_BEFORE_EXPIRY = False


# ============================================================
# CUSTOM COVER NASIONAL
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
