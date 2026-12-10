"""Settings, read from environment variables (see .env.example). Nothing secret lives here."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DOCS = DATA / "docs"
INDEX = DATA / "index"
RESULTS = ROOT / "results"
LOGS = Path(os.environ.get("KB_LOGS", ROOT / "logs"))

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")
# Where search embeddings go. On a shared machine, point this at a CPU-only Ollama so embedding calls never
# unload the model another job has on the graphics card.
EMBED_URL = os.environ.get("EMBED_URL", OLLAMA_URL)

# The two local models compared, and the model the chat app uses by default.
SMALL = os.environ.get("SMALL_MODEL", "qwen2.5:1.5b")
LARGE = os.environ.get("LARGE_MODEL", "qwen3:14b")
APP_MODEL = os.environ.get("APP_MODEL", LARGE)
# Embeddings for search. Runs on the CPU so indexing never needs the graphics card.
EMBED = os.environ.get("EMBED_MODEL", "embeddinggemma")
# The judge comes from a different model family than the models it grades (Qwen and Claude).
JUDGE = os.environ.get("JUDGE_MODEL", "gemma4:12b")
# The cloud column. Runs only when ALLOW_CLOUD=1. CLOUD_VIA=claude_code (default) sends each question through the
# Claude Code command line (`claude -p`, signed-in subscription); CLOUD_VIA=api uses ANTHROPIC_API_KEY instead.
CLOUD = os.environ.get("CLOUD_MODEL", "claude-haiku-5-5")
CLOUD_VIA = os.environ.get("CLOUD_VIA", "claude_code")
CLOUD_SPEND_CAP_USD = float(os.environ.get("CLOUD_SPEND_CAP_USD", "10"))

SEED = int(os.environ.get("SEED", "7"))
TOP_K = int(os.environ.get("TOP_K", "6"))

# ---- Who may see what. Folders under data/docs/ are the permission groups, as on an office file share.
FOLDERS = {
    "procedures": "Office procedures and training",
    "carriers": "Carrier underwriting guidelines",
    "handbook": "Employee handbook",
    "accounting": "Price and commission sheets",
    "hr": "HR: pay and reviews",
}
STAFF_ALL = ["procedures", "carriers", "handbook"]
# From SHARED_FACTS.md. The HR folder is Diane Marlow and Teresa Okafor only.
STAFF = {
    "Diane Marlow": ("Owner and principal agent", list(FOLDERS)),
    "Roy Finch": ("Partner, commercial lines producer", STAFF_ALL + ["accounting"]),
    "Teresa Okafor": ("Office manager (HR and bookkeeping)", list(FOLDERS)),
    "Calvin Brandt": ("Commercial lines producer", STAFF_ALL),
    "Monica Ruelas": ("Commercial account manager", STAFF_ALL),
    "Jared Pickett": ("Commercial account manager", STAFF_ALL),
    "Lena Hutchins": ("Certificates and commercial service", STAFF_ALL),
    "Sofia Delgado": ("Personal lines producer", STAFF_ALL),
    "Grant Whitley": ("Personal lines account manager", STAFF_ALL),
    "Patrice Nolan": ("Personal lines account manager", STAFF_ALL),
    "Evan Sorensen": ("Claims advocate", STAFF_ALL),
    "Marisol Tate": ("Receptionist and mail intake", ["procedures", "handbook"]),
    "Owen Brightwater": ("Accounting clerk", ["procedures", "handbook", "accounting"]),
    "Kayla Ingram": ("Marketing and front desk", ["handbook"]),
}
ADMINS = {"Diane Marlow", "Teresa Okafor"}          # may open the admin view

# Who to ask when the documents don't have the answer. First matching keyword wins.
WHO_TO_ASK = [
    (("salary", "pay ", "raise", "review", "bonus", "pto", "vacation", "benefit", "401", "hiring", "discipline"),
     "Teresa Okafor (office manager)"),
    (("commission", "invoice", "billing", "premium payment", "refund", "trust account", "fee"),
     "Owen Brightwater (accounting)"),
    (("claim", "adjuster", "loss", "accident", "damage"), "Evan Sorensen (claims advocate)"),
    (("certificate", "cert ", "additional insured", "waiver"), "Lena Hutchins (certificates)"),
    (("home", "auto", "umbrella", "renters", "boat", "personal"), "Sofia Delgado (personal lines)"),
    (("carrier", "underwrit", "contractor", "restaurant", "bop", "liability", "workers", "commercial"),
     "Roy Finch (commercial lines)"),
]
WHO_TO_ASK_DEFAULT = "Teresa Okafor (office manager)"


def who_to_ask(question):
    q = " " + question.lower() + " "
    for words, person in WHO_TO_ASK:
        if any(w in q for w in words):
            return person
    return WHO_TO_ASK_DEFAULT


FOLDER_OWNER = {"hr": "Teresa Okafor", "accounting": "Owen Brightwater or Teresa Okafor",
                "carriers": "your team lead", "procedures": "your team lead", "handbook": "Teresa Okafor"}
