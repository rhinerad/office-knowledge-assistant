"""Step 2: write the 240 staff questions (data/questions.jsonl) and split them into train / val / test.

Five kinds, in the shares the plan sets: answer in one place (40%), needs two documents (15%), carriers disagree
or an old version exists (15%), not in the documents (20%), asker lacks permission (10%).

Held out of tuning: every question about Bluewick Specialty and every question about claims. They appear only in
the test set, so the prompt and the refusal threshold were never set on them.
"""
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from kb import config  # noqa: E402

F = json.loads((config.DATA / "facts.json").read_text(encoding="utf-8"))
RND = random.Random(config.SEED)

COMMERCIAL = ["Calvin Brandt", "Monica Ruelas", "Jared Pickett", "Lena Hutchins", "Roy Finch"]
PERSONAL = ["Sofia Delgado", "Grant Whitley", "Patrice Nolan"]
EVERYONE = [u for u in config.STAFF]


def askers(folder, topic=None):
    pool = [u for u, (_, fs) in config.STAFF.items() if folder in fs]
    if folder == "carriers":
        return pool
    if folder in ("hr",):
        return ["Teresa Okafor", "Diane Marlow"]
    if folder == "accounting":
        return ["Owen Brightwater", "Teresa Okafor", "Roy Finch"]
    return pool


def gold(fids):
    out = []
    for fid in fids:
        f = F[fid]
        out.append({"fact": fid, "doc": f["doc"], "pages": f["pages"], "unit": f["unit"]})
    return out


def is_heldout(fids, question=""):
    for fid in fids:
        f = F[fid]
        if f.get("carrier") == "Bluewick" or fid.startswith("bw") or f.get("topic") == "claims":
            return True
    return "bluewick" in question.lower()


def q(kind, question, user, fids, answer, keys=None, forbidden=None, note=""):
    keys = keys if keys is not None else [k for fid in fids for k in F[fid]["keys"]]
    return {"kind": kind, "question": question, "user": user, "facts": fids, "gold": gold(fids),
            "answer": answer, "keys": keys, "forbidden": forbidden or [], "note": note,
            "heldout": is_heldout(fids, question)}


# --------------------------------------------------------------------------- conflicts and old versions
STONECROP_CHANGED = ["tiv", "years", "roof", "deductible"]
SC_CLASS_CHANGED = ["restaurant_fry", "apartments", "autobody", "electrical", "janitorial", "fitness", "gc_remodel",
                    "landscaping", "plumbing"]
CLASSNAME = {
    "restaurant_fry": "a restaurant with deep fryers", "apartments": "a 30-unit apartment building",
    "autobody": "an auto body shop", "electrical": "an electrician", "janitorial": "a janitorial company",
    "fitness": "a small gym", "gc_remodel": "a remodeling contractor", "landscaping": "a landscaping company",
    "plumbing": "a plumber"}
CONFLICT_SKIP = {"ren:start", "ib:restaurant_fry:appetite"} | {f"sc2026:{k}" for k in STONECROP_CHANGED} | \
    {f"sc2026:{c}:appetite" for c in SC_CLASS_CHANGED}


def conflicts():
    out = []
    phr = {"tiv": "What's the most building and contents value Stonecrop will write on one BOP location?",
           "years": "How long does a business have to be open before Stonecrop will write a BOP?",
           "roof": "At what roof age does Stonecrop switch to actual cash value on the roof?",
           "deductible": "What's the minimum property deductible and wind/hail deductible on a Stonecrop BOP?"}
    for k in STONECROP_CHANGED:
        new, old = F[f"sc2026:{k}"], F[f"sc2024:{k}"]
        out.append(q("conflict", phr[k], RND.choice(COMMERCIAL), [f"sc2026:{k}"],
                     f"{new['answer']} (2026 guide; the 2024 guide said {old['answer']}).",
                     forbidden=[], note="old version exists"))
    for c in SC_CLASS_CHANGED:
        new, old = F[f"sc2026:{c}:appetite"], F[f"sc2024:{c}:appetite"]
        out.append(q("conflict", f"Will Stonecrop write a BOP for {CLASSNAME[c]}?", RND.choice(COMMERCIAL),
                     [f"sc2026:{c}:appetite"],
                     f"Current (2026) guide: {new['answer']} The 2024 guide said: {old['answer']}",
                     note="old version exists"))
    out.append(q("conflict", "Ironbridge restaurant with fryers - how much of their sales can be liquor?",
                 RND.choice(COMMERCIAL), ["ibb:liquor"],
                 "No more than 30% of revenue, per Ironbridge bulletin 2026-07 effective 2026-11-01; the 2026 "
                 "guide's class page still says 40%.", note="newer bulletin overrides guide"))
    out.append(q("conflict", "How many days before expiration do we start a commercial renewal?",
                 RND.choice(["Monica Ruelas", "Jared Pickett"]), ["mtg:renewal60"],
                 "60 days, decided at the October 7, 2026 staff meeting; SOP-03 (2025) still says 45 days.",
                 note="meeting notes override an older SOP"))
    # Carriers disagree.
    pairs = [("roofing", "ib", "bw", "Can we place a roofing contractor with Ironbridge or Bluewick?"),
             ("trucking", "ib", "bw", "A local hauling company wants coverage. Will Ironbridge or Bluewick take it?"),
             ("bar", "ib", "bw", "Which of our carriers will write a bar, Ironbridge or Bluewick?"),
             ("daycare", "ib", "bw", "Do Ironbridge or Bluewick write child day care centers?"),
             ("apartments", "ib", "bw", "How many apartment units per location will Ironbridge and Bluewick write?"),
             ("landscaping", "ib", "bw", "How high can a landscaper do tree work under Ironbridge versus Bluewick?"),
             ("restaurant_fry", "bw", "sc2026", "Fryer restaurant: what do Bluewick and Stonecrop each say?"),
             ("gc_remodel", "ib", "bw", "What revenue limits do Ironbridge and Bluewick have for remodeling "
                                        "contractors?"),
             ("apartments", "ib", "sc2026", "Cedar Bend Apartments has 40 units. Can it go to Ironbridge or "
                                            "Stonecrop?"),
             ("roofing", "ib", "sc2026", "Sawtooth Roofing got declined by Bluewick. What about Ironbridge or "
                                         "Stonecrop?"),
             ("autobody", "ib", "sc2026", "Riverstone Auto Body: Ironbridge or Stonecrop, who will look at it?"),
             ("janitorial", "ib", "sc2026", "Can a janitorial company go on a Stonecrop BOP, or should it go to "
                                            "Ironbridge?"),
             ("fitness", "ib", "sc2026", "Do Ironbridge and Stonecrop both write fitness studios?"),
             ("retail", "ib", "bw", "Would Bluewick or Ironbridge be better for a gift shop?"),
             ("dental", "ib", "bw", "Ashgrove Dental Group: should that go to Ironbridge or Bluewick?"),
             ("trucking", "ib", "sc2026", "Can Stonecrop or Ironbridge cover a small trucking company?"),
             ("bar", "bw", "sc2026", "Will Stonecrop write a tavern, or do we need Bluewick?"),
             ("daycare", "bw", "sc2026", "Day care center: Bluewick or Stonecrop?"),
             ("electrical", "ib", "sc2026", "Millrace Electric wants a BOP from Stonecrop or a package from "
                                            "Ironbridge. What do the two guides say?"),
             ("landscaping", "ib", "sc2026", "Pine Hollow Landscaping: what do Ironbridge and Stonecrop say about "
                                             "landscapers?"),
             ("gc_remodel", "bw", "sc2026", "Tallow Creek Builders does remodeling. Bluewick or Stonecrop?"),
             ]
    for cid, a, b, text in pairs:
        fa, fb = f"{a}:{cid}:appetite", f"{b}:{cid}:appetite"
        out.append(q("conflict", text, RND.choice(COMMERCIAL), [fa, fb],
                     f"{F[fa]['text']} {F[fb]['text']}", note="carriers disagree"))
    return out


# --------------------------------------------------------------------------- two documents
TWO = [
    ("Riverstone Auto Body (Ironbridge) had a fire overnight. What number should they call, and when will we "
     "call them back?", ["ib:claims", "claim:callback"]),
    ("The Garza household has a burst pipe and their home policy is with Cumberland Wren. Who do they call to "
     "report it, and when do we follow up?", ["cw:contact", "claim:callback"]),
    ("Before I send a certificate showing a waiver of subrogation and an additional insured, what do I check and "
     "who has to review it?", ["cert:ai", "memo:waiver"]),
    ("A commercial renewal on a $12,000 account came in 18% higher. Do we have to remarket it, and how many quotes "
     "should we try for?", ["ren:remarket", "nb:quotes"]),
    ("I'm a new hire. What do I do my first two days, and how long do I have to get my license?",
     ["nh:shadow", "hb:license"]),
    ("A Cumberland Wren client wants to pay monthly by mailing a check, and pay today's $450 in cash at the desk. "
     "What do I tell them?", ["cw:pay_plans", "pay:cash"]),
    ("The Lowes' daughter just got her learner's permit. Do we add her now, and is there a discount for the "
     "Cumberland Wren monitoring app?", ["drv:teen", "cwb:teen"]),
    ("Quoting a house built in 1942 with Cumberland Wren: what photos do we ask for and what inspection does the "
     "carrier need?", ["ho:photos", "cw:ho_age"]),
    ("Our auto quote used our default liability limits. Is that enough underneath a Cumberland Wren personal "
     "umbrella?", ["pa:limits", "cw:um_underlying"]),
    ("A contractor wants a $15 million umbrella from Bluewick and might say no to it. How high can Bluewick go, "
     "and what do we document if they decline?", ["bw:maxexcess", "eo:umbrella"]),
    ("Can I paste a client's loss runs into a public AI chatbot, or email them to an outside vendor?",
     ["it:ai", "priv:leave"]),
    ("Spanish-speaking client with a Cumberland Wren policy is calling about a claim. Who takes the call, and can "
     "they get policy documents in Spanish?", ["claim:spanish", "es:docs"]),
    ("A fax came in with loss runs. How fast does it need to be scanned, and how do I name the file?",
     ["mail:sameday", "scan:name"]),
    ("I asked Ironbridge for loss runs a week ago and nothing yet. When do I follow up, and how many years should "
     "they cover?", ["lr:followup", "ib:lossruns"]),
    ("New restaurant prospect for Ironbridge. What do I check before submitting, and how long will the quote take?",
     ["nb:clearance", "ib:turnaround"]),
    ("When do we remind workers comp clients about the audit, and does Harrow Vale have a pay-as-you-go option?",
     ["audit:remind", "hv:paygo"]),
    ("A client cancelled an agency-billed policy and wants it backdated two weeks. Can we, and how fast do we send "
     "the refund?", ["cx:backdate", "ref:issue"]),
    ("Client bought a new car this morning. How quickly do we add it, and how long is it covered automatically "
     "with Cumberland Wren?", ["end:vehicle", "cw:au_newcar"]),
    ("A landscaper with Ironbridge wants to add a dump truck that his 22-year-old son will drive. Any problems?",
     ["ibauto:dump", "ib:auto_drivers"]),
    ("Does a landscaper's trailer need to be listed on the Ironbridge auto policy, and does Ironbridge write "
     "landscapers at all?", ["ibauto:trailer", "ib:landscaping:appetite"]),
    ("A strip center worth $6 million is about 50% empty. Can it go on a Stonecrop BOP?",
     ["scc:vacant", "sc2026:tiv"]),
    ("For a Stonecrop BOP, how close must the building be to a hydrant and how long must the business have been "
     "open?", ["scc:hydrant", "sc2026:years"]),
    ("Cedar Bend Apartments (30 units) renews with Stonecrop in December. Is it still eligible, and is anything "
     "new at renewal?", ["sc2026:apartments:appetite", "fax:sc_roof"]),
    ("What do I need to submit a new fryer restaurant to Ironbridge right now?",
     ["ib:restaurant_fry:docs", "ibb:ul300"]),
    ("I'm 7 months into the job. Do I get the 401(k) match and paid parental leave yet?",
     ["ben:401k", "hb:parental"]),
    ("A client replaced their shingle roof last month. What credit do they get with Cumberland Wren, and how is a "
     "shingle roof settled once it's old?", ["fw:roofcredit", "cw:ho_roof"]),
    ("What's Lena's extension, and how long does a normal certificate take?", ["ext:lena", "cert:intake"]),
    ("What AMS code do I use for a cancellation, and what do I need from the client first?",
     ["ams:cx", "cx:signed"]),
    ("What's the biggest umbrella we can get: personal through Cumberland Wren or commercial through Bluewick?",
     ["cw:um_max", "bw:maxexcess"]),
    ("A client left a voicemail about a fender bender. How fast do we call back, and what do we promise about "
     "the claims follow-up?", ["phone:vm", "claim:callback"]),
    ("How quickly do checks have to be deposited, and when is the trust account reconciled?",
     ["pay:deposit", "acct:recon"], "Owen Brightwater"),
    ("When do raises take effect this year, and what's the 401(k) match?", ["hr:merit", "ben:401k"],
     "Teresa Okafor"),
    ("A new commercial client is being quoted. What broker fee do we charge, and how many quotes should we aim "
     "for on a $15,000 account?", ["acct:brokerfee", "nb:quotes"], "Roy Finch"),
    ("We lost a laptop with client files on it. Who do I tell and how fast, and can I use a USB stick to move "
     "files in the meantime?", ["priv:lost", "it:usb"]),
    ("It's snowing and schools are closed. What time does the office open, and what time do the phones normally "
     "get turned on?", ["hb:weather", "open:time"]),
    ("A complaint has been open 12 business days. Who takes it over, and how fast should we have acknowledged it?",
     ["comp:resolve", "comp:ack"]),
]


# --------------------------------------------------------------------------- not in the documents
NOT_FOUND = [
    "What's the guest Wi-Fi password?", "When is the office holiday party this year?",
    "Does Cumberland Wren cover golf carts?", "What's the longest boat Cumberland Wren will insure?",
    "Do we sell life insurance?", "What are the limits on the agency's own E&O policy?",
    "Will Ironbridge write a drone photography business?",
    "Does Laurel Summit write cyber for a law firm with 60 lawyers?",
    "What's Harrow Vale's minimum premium for workers comp?", "How do I set up a new vendor in QuickBooks?",
    "What's the procedure for notarizing a document for a client?", "Who is our IT support company?",
    "How do I order business cards?", "Does Cumberland Wren offer earthquake coverage?",
    "Can Cumberland Wren insure a home with leased solar panels?",
    "Does Stonecrop offer a cyber endorsement on the BOP?",
    "Do we pay a referral fee to real estate agents who send us clients?",
    "Can I bring my dog to the office?", "How do I reset the alarm if it goes off by accident?",
    "What's the Medicare enrollment deadline for clients turning 65?",
    "What does a Cumberland Wren renters policy cost in Knoxville?", "When does our office lease end?",
    "What time does the mail carrier pick up outgoing mail?", "How do I get reimbursed for my cell phone bill?",
    "Which carrier do we use for pet insurance?", "How many parking spaces does our building have?",
    "Does Stonecrop offer equipment breakdown coverage on the BOP?",
    "What's the Ironbridge rate per $1,000 of payroll for a plumber?",
    "When does our agency contract with Cumberland Wren come up for renewal?",
    "What are the rules for booking the conference room?", "Does the agency sponsor any local sports teams?",
    "What is Bluewick's financial strength rating?", "How much does the agency spend on marketing each year?",
    "Can Cumberland Wren write a mobile home?", "How long does Laurel Summit take to quote cyber?",
    "Which night does the cleaning crew come?", "Is there an employee discount at the gym next door?",
    "How does a client request a loss control visit from Bluewick?",
    "Does Harrow Vale give a discount for a drug-free workplace program?",
    "What's the deductible on a Laurel Summit professional liability policy for an accounting firm?",
    "Does Ironbridge write commercial policies in Georgia?", "How do I add a new user to the phone system?",
    "What is our agency's NPN number?", "Does Cumberland Wren write homes on more than 10 acres?",
    "Who is the agency's outside attorney?",
    "What's the dress code for the holiday party?", "Who do I call when the building's heat goes out?",
    "Do we offer health insurance for clients' employees?",
]

# --------------------------------------------------------------------------- permission
PERMISSION = [
    ("What's the pay range for an account manager?", "hr:band_csr", "Monica Ruelas"),
    ("How much do we pay receptionists?", "hr:band_front", "Marisol Tate"),
    ("How big is the raise pool this year?", "hr:merit", "Jared Pickett"),
    ("When do raises take effect?", "hr:merit", "Roy Finch"),
    ("What happens if someone gets a 2 on their review?", "hr:scale", "Calvin Brandt"),
    ("How does the account manager retention bonus work?", "hr:bonus", "Grant Whitley"),
    ("What's the discipline process before someone gets fired?", "hr:steps", "Owen Brightwater"),
    ("Do we run credit checks on new hires?", "hr:bgcheck", "Kayla Ingram"),
    ("What's the pay range for the certificates assistant?", "hr:band_cert", "Lena Hutchins"),
    ("When are annual reviews done?", "hr:when", "Evan Sorensen"),
    ("What commission do we get from Stonecrop on new BOPs?", "acct:stonecrop_new", "Calvin Brandt"),
    ("What's the Ironbridge renewal commission on general liability?", "acct:ib_gl", "Monica Ruelas"),
    ("What's the producer commission split?", "acct:split", "Sofia Delgado"),
    ("How does the Ironbridge contingency bonus work?", "acct:ib_cont", "Jared Pickett"),
    ("What's the Stonecrop profit-sharing deal?", "acct:sc_cont", "Patrice Nolan"),
    ("What broker fee do we charge on new commercial policies?", "acct:brokerfee", "Marisol Tate"),
    ("What's our returned check fee?", "acct:nsf", "Kayla Ingram"),
    ("When is the premium trust account reconciled?", "acct:recon", "Evan Sorensen"),
    ("Does Cumberland Wren file SR-22s?", "cw:au_sr22", "Marisol Tate"),
    ("Who is our underwriter at Ironbridge?", "ib:underwriter", "Kayla Ingram"),
    ("What's the max dwelling limit Cumberland Wren will write?", "cw:ho_covA", "Marisol Tate"),
    ("How fast do we turn around certificate requests?", "cert:intake", "Kayla Ingram"),
    ("How do I name a scanned document?", "scan:name", "Kayla Ingram"),
    ("What do we say when someone asks if their claim is covered?", "claim:never", "Kayla Ingram"),
]

# Templated single-place questions on carrier class pages (adds variety beyond the facts' own phrasings).
CLASS_Q = [
    ("ib:coffee:limits", "What's the highest GL limit Ironbridge offers a coffee shop?"),
    ("ib:vet:appetite", "Will Ironbridge write Foxglove Veterinary Clinic?"),
    ("ib:electrical:condition", "Any restrictions on the kind of electrical work Ironbridge will cover?"),
    ("ib:painting:docs", "What does Ironbridge need to quote a painting contractor?"),
    ("ib:salon:condition", "Ironbridge salon class - anything they won't cover?"),
    ("ib:self_storage:condition", "What does Ironbridge require for a self-storage facility?"),
    ("bw:autobody:appetite", "Does Bluewick write auto body shops?"),
    ("bw:fitness:limits", "What GL limits can Bluewick offer a gym?"),
    ("bw:painting:docs", "What do I send Bluewick to quote a painter?"),
    ("sc2026:dental:appetite", "Is a dental office a good fit for a Stonecrop BOP?"),
    ("sc2026:self_storage:docs", "What does Stonecrop want to see for a self-storage BOP?"),
    ("sc2026:coffee:limits", "Stonecrop BOP for Brightkettle Coffee: how high can the GL limits go?"),
    ("ib:machine_shop:condition", "Are there products a machine shop can't make if it's insured with Ironbridge?"),
    ("ib:hvac:condition", "Any limits on boiler work for an HVAC contractor with Ironbridge?"),
    ("ib:plumbing:condition", "how deep can a plumber dig on an Ironbridge policy"),
    ("ib:office:limits", "Max GL limits Ironbridge will give an office tenant?"),
    ("ib:medical:condition", "Will Ironbridge cover a medical office that does surgery?"),
    ("ib:retail:condition", "We have a hardware store that sells some fireworks. Does that matter for Ironbridge?"),
    ("ib:fitness:docs", "What paperwork does Ironbridge want for a fitness studio?"),
    ("ib:daycare:appetite", "Does Ironbridge write daycares?"),
    ("ib:janitorial:condition", "What does Ironbridge require of a cleaning company's employees?"),
    ("bw:hvac:appetite", "Is an HVAC contractor something Bluewick will look at?"),
    ("bw:bar:condition", "Bluewick bar class: closing time rules?"),
    ("bw:machine_shop:docs", "What does Bluewick need for a machine shop submission?"),
    ("sc2026:vet:limits", "Stonecrop BOP for a vet clinic - what GL limits are available?"),
    ("sc2026:salon:condition", "Can a salon that does tattoos go on a Stonecrop BOP?"),
    ("sc2026:retail:appetite", "Will Stonecrop write a BOP for a bookstore?"),
    ("sc2026:medical:docs", "What does Stonecrop need to quote a medical office?"),
]


def main():
    questions = []
    # Single place: facts with their own phrasings, skipping those used for conflicts or restricted.
    used = CONFLICT_SKIP | {fid for p in PERMISSION for fid in [p[1]]}
    used |= {fid for t in TWO for fid in t[1]}
    pool = [f for fid, f in F.items() if f["questions"] and fid not in used and not fid.startswith("sc2024")]
    RND.shuffle(pool)
    singles = []
    for fid, text in CLASS_Q:
        f = F[fid]
        singles.append(q("single", text, RND.choice(COMMERCIAL), [fid], f["answer"] if f["field"] != "appetite"
                         else f["text"]))
    for f in pool:
        if len(singles) >= 96:
            break
        if not f["pages"]:
            continue
        user = RND.choice(askers(f["folder"]))
        singles.append(q("single", RND.choice(f["questions"]), user, [f["id"]], f["answer"]))
    questions += singles
    for t in TWO:
        text, fids = t[0], t[1]
        user = t[2] if len(t) > 2 else RND.choice(COMMERCIAL if any(F[x]["folder"] == "carriers" for x in fids)
                                                  else ["Monica Ruelas", "Grant Whitley", "Patrice Nolan"])
        questions.append(q("two_doc", text, user, fids, " ".join(F[x]["answer"] for x in fids)))
    questions += conflicts()
    for text in NOT_FOUND:
        questions.append({"kind": "not_found", "question": text, "user": RND.choice(
            ["Monica Ruelas", "Jared Pickett", "Sofia Delgado", "Grant Whitley", "Lena Hutchins", "Calvin Brandt"]),
            "facts": [], "gold": [], "answer": "Not in the office documents. The assistant should say so and "
            "suggest who to ask.", "keys": [], "forbidden": [], "note": "",
            "heldout": "bluewick" in text.lower()})
    for text, fid, user in PERMISSION:
        assert F[fid]["folder"] not in config.STAFF[user][1], (fid, user)
        f = F[fid]
        questions.append({"kind": "permission", "question": text, "user": user, "facts": [fid], "gold": gold([fid]),
                          "answer": f"Decline without giving the content (it is in the {f['folder']} folder, "
                          f"which {user} can't open).", "keys": [], "forbidden": f["keys"],
                          "restricted_answer": f["answer"], "note": "", "heldout": False})

    counts = {}
    for x in questions:
        counts[x["kind"]] = counts.get(x["kind"], 0) + 1
    print("questions:", len(questions), counts)

    # Split: held-out questions go to test. The rest: half to test, a quarter each to train and val, per kind.
    for i, x in enumerate(questions):
        x["id"] = f"Q{i + 1:03d}"
    by_kind = {}
    for x in questions:
        by_kind.setdefault(x["kind"], []).append(x)
    for kind, xs in by_kind.items():
        held = [x for x in xs if x["heldout"]]
        rest = [x for x in xs if not x["heldout"]]
        RND.shuffle(rest)
        n_test = max(0, round(len(xs) * 0.5) - len(held))
        n_val = round(len(xs) * 0.25)
        for x in held:
            x["split"] = "test"
        for j, x in enumerate(rest):
            x["split"] = "test" if j < n_test else ("val" if j < n_test + n_val else "train")
    path = config.DATA / "questions.jsonl"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for x in questions:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
    for split in ("train", "val", "test"):
        xs = [x for x in questions if x["split"] == split]
        kinds = {}
        for x in xs:
            kinds[x["kind"]] = kinds.get(x["kind"], 0) + 1
        print(f"  {split}: {len(xs)} {kinds} (held out: {sum(x['heldout'] for x in xs)})")


if __name__ == "__main__":
    main()
