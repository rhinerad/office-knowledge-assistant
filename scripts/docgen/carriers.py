"""Carrier underwriting guidelines for four invented carriers (Ironbridge, Cumberland Wren, Bluewick, Stonecrop),
including the superseded 2024 Stonecrop guide, carrier bulletins and a contacts spreadsheet."""
from .base import Doc, title_block

# (id, name, hazard 1-5, condition shared by all carriers that write it)
CLASSES = [
    ("restaurant_nofry", "Restaurants - no deep fryers or open-flame grills", 2,
     "No deep fat fryers or open-flame grills. Flat-top griddles are allowed under a vented hood."),
    ("restaurant_fry", "Restaurants - with deep fryers or grills", 4,
     "A UL 300 wet-chemical fire suppression system over all cooking surfaces, and hood and duct cleaning by a "
     "licensed vendor at least every 6 months."),
    ("coffee", "Coffee shops and bakeries", 2,
     "Roasting on the premises is limited to batches of 50 pounds or less, with an afterburner on the roaster."),
    ("retail", "Retail stores (clothing, gifts, hardware, books)", 1,
     "Sales of firearms, fireworks or vape products must be less than 10% of total sales."),
    ("apartments", "Apartment buildings (lessor's risk)", 3,
     "Buildings built before 1980 must have updated wiring (no knob-and-tube or aluminum branch wiring)."),
    ("office", "Office buildings and office tenants", 1,
     "At least 75% of the floor area must be office occupancy; the rest may be light retail."),
    ("autobody", "Auto repair and body shops", 4,
     "Spray painting only in an enclosed, sprinklered spray booth. No towing or wrecker operations."),
    ("dental", "Dental offices", 1,
     "Dental professional liability is placed separately. Practices offering IV sedation must be referred."),
    ("medical", "Medical offices (non-surgical)", 2,
     "No surgery under general anesthesia and no overnight patient stays."),
    ("vet", "Veterinary clinics", 2,
     "Overnight boarding is limited to 20 animals. Grooming-only shops use the salon class instead."),
    ("landscaping", "Landscaping and lawn care", 3,
     "Pesticide or herbicide application only by a holder of a state pest control charter. Snow plowing must be "
     "referred."),
    ("electrical", "Electrical contractors", 3,
     "No work above 600 volts and no work on utility-owned lines or poles."),
    ("plumbing", "Plumbing contractors", 3,
     "No excavation deeper than 10 feet. Gas line work is limited to residential service lines."),
    ("hvac", "HVAC contractors", 3,
     "The insured must hold a state contractor license. No boiler work above 15 psi."),
    ("gc_remodel", "General contractors - residential remodeling", 4,
     "Certificates of insurance must be collected from every subcontractor. No new tract-home construction."),
    ("roofing", "Roofing contractors", 5,
     "Residential re-roofing only. No hot tar, torch-down or spray-foam roofing."),
    ("painting", "Painting contractors (interior and exterior)", 3,
     "No work above three stories. Lead-safe certification required for work on homes built before 1978."),
    ("janitorial", "Janitorial and cleaning services", 2,
     "Background checks on all employees, and an employee dishonesty (crime) bond of at least $25,000."),
    ("salon", "Beauty salons and barber shops", 2,
     "No tattooing, piercing or permanent makeup."),
    ("fitness", "Fitness studios and gyms", 3,
     "A signed liability waiver from every member. No boxing or martial arts sparring."),
    ("daycare", "Child day care centers", 5,
     "A current state child care license and staff background checks."),
    ("machine_shop", "Machine shops and light manufacturing", 3,
     "No parts for aircraft, firearms or medical implants."),
    ("trucking", "Trucking - local hauling", 5,
     "No hazardous materials. All drivers at least 23 years old with 2 years of commercial driving experience."),
    ("bar", "Bars and taverns", 5,
     "Liquor liability required. Closing time no later than 1:00 a.m."),
    ("self_storage", "Self-storage facilities", 2,
     "Gated site with keypad entry and video recording. Vehicle storage limited to 20% of units."),
]
CLASS = {c[0]: c for c in CLASSES}

BASE_DOCS = ["Completed commercial application signed by the insured",
             "Loss runs for the past 3 years, valued within the last 90 days"]
EXTRA_DOCS = {
    "restaurant_nofry": ["Menu", "Photos of the cooking line"],
    "restaurant_fry": ["Menu", "UL 300 suppression system inspection report", "Hood cleaning invoice from the last 6 months"],
    "coffee": ["Menu", "Roaster specifications if roasting on site"],
    "retail": ["List of products sold with percentage of sales"],
    "apartments": ["Rent roll", "Year built and dates of roof, wiring, plumbing and heating updates"],
    "office": ["Tenant list with occupancies"],
    "autobody": ["Spray booth specifications", "Description of all services performed"],
    "dental": ["List of procedures performed"],
    "medical": ["List of procedures performed", "Number of physicians and staff"],
    "vet": ["Number of animals boarded overnight"],
    "landscaping": ["Contractor supplemental questionnaire", "Copy of pest control charter if applying chemicals"],
    "electrical": ["Contractor supplemental questionnaire", "Copy of state contractor license",
                   "Percentage of residential, commercial and industrial work"],
    "plumbing": ["Contractor supplemental questionnaire", "Copy of state contractor license"],
    "hvac": ["Contractor supplemental questionnaire", "Copy of state contractor license"],
    "gc_remodel": ["Contractor supplemental questionnaire", "Sample subcontract agreement",
                   "List of the 3 largest jobs in the past year"],
    "roofing": ["Roofing supplemental questionnaire", "Photos of 3 completed jobs", "Fall protection program"],
    "painting": ["Contractor supplemental questionnaire", "Lead-safe certification"],
    "janitorial": ["Copy of the crime bond", "List of accounts served"],
    "salon": ["List of services offered"],
    "fitness": ["Sample member waiver", "Class schedule"],
    "daycare": ["Copy of state child care license", "Abuse and molestation prevention policy"],
    "machine_shop": ["List of products made and industries served"],
    "trucking": ["Driver list with dates of birth and license numbers", "Vehicle schedule", "Motor vehicle reports"],
    "bar": ["Liquor license", "Food and liquor sales split", "Security procedures"],
    "self_storage": ["Rental agreement", "Site photos"],
}


def _limits(occ, agg):
    return f"${occ:,} each occurrence / ${agg:,} aggregate"


# ---------------------------------------------------------------- per carrier appetites
def ironbridge_row(cid, hazard):
    over = {
        "roofing": ("Refer to underwriter", "Residential re-roofing up to 2 stories only, with a written fall "
                    "protection program."),
        "trucking": ("Acceptable - commercial auto only", "Up to 10 power units, operating radius of 200 miles or "
                     "less. General liability is not offered for this class."),
        "daycare": ("Prohibited", "Ironbridge does not write child day care centers."),
        "bar": ("Prohibited", "Ironbridge does not offer liquor liability, so bars and taverns are not written."),
        "restaurant_fry": ("Acceptable", "Liquor sales must be no more than 40% of revenue."),
        "apartments": ("Acceptable", "Up to 48 units per location."),
        "landscaping": ("Acceptable", "No tree trimming or removal above 15 feet."),
        "gc_remodel": ("Refer to underwriter", "Annual revenue up to $3,000,000."),
        "autobody": ("Refer to underwriter", ""),
        "vet": ("Preferred", "Ironbridge does not cover animal bailee liability; place it separately."),
    }
    app = {1: "Preferred", 2: "Preferred", 3: "Acceptable", 4: "Refer to underwriter", 5: "Refer to underwriter"}[hazard]
    app, note = over.get(cid, (app, ""))
    occ, agg = (2_000_000, 4_000_000) if hazard <= 3 else (1_000_000, 2_000_000)
    return app, note, (occ, agg)


def bluewick_row(cid, hazard):
    over = {
        "roofing": ("Prohibited", "Bluewick does not write roofing contractors of any kind."),
        "trucking": ("Prohibited", "Bluewick does not write trucking or hauling operations."),
        "bar": ("Acceptable", "Liquor liability included. Sales of liquor up to 70% of revenue."),
        "daycare": ("Refer to underwriter", "Abuse and molestation coverage is sublimited to $100,000."),
        "restaurant_fry": ("Acceptable", "Liquor sales up to 50% of revenue."),
        "apartments": ("Acceptable", "Older buildings welcome; up to 100 units per location."),
        "landscaping": ("Acceptable", "Tree work allowed up to 30 feet; above that is prohibited."),
        "gc_remodel": ("Acceptable", "Annual revenue up to $10,000,000. Subcontracted cost may not exceed 70%."),
        "autobody": ("Acceptable", ""),
    }
    if hazard <= 2 and cid not in over:
        return ("Not a target class", "Place with a standard carrier such as Ironbridge or Stonecrop.",
                None)
    app = "Acceptable" if hazard <= 4 else "Refer to underwriter"
    app, note = over.get(cid, (app, ""))
    return app, note, (1_000_000, 2_000_000)


STONECROP_2026 = {
    "restaurant_nofry": ("Preferred", ""), "restaurant_fry": ("Refer to underwriter", ""),
    "coffee": ("Preferred", ""), "retail": ("Preferred", ""),
    "apartments": ("Acceptable", "Up to 36 units per location."), "office": ("Preferred", ""),
    "autobody": ("Prohibited", "Auto service risks are no longer eligible for the BOP."),
    "dental": ("Preferred", ""), "medical": ("Preferred", ""), "vet": ("Acceptable", ""),
    "landscaping": ("Acceptable", "Annual revenue under $1,500,000."),
    "electrical": ("Acceptable", "Annual revenue under $1,500,000."),
    "plumbing": ("Acceptable", "Annual revenue under $1,500,000."),
    "hvac": ("Acceptable", "Annual revenue under $1,500,000."),
    "gc_remodel": ("Refer to underwriter", ""), "roofing": ("Prohibited", ""),
    "painting": ("Acceptable", "Annual revenue under $1,500,000."),
    "janitorial": ("Prohibited", "Janitorial services are no longer eligible for the BOP."),
    "salon": ("Acceptable", ""), "fitness": ("Refer to underwriter", ""), "daycare": ("Prohibited", ""),
    "machine_shop": ("Refer to underwriter", ""), "trucking": ("Prohibited", ""), "bar": ("Prohibited", ""),
    "self_storage": ("Acceptable", ""),
}
STONECROP_2024 = dict(STONECROP_2026)
STONECROP_2024.update({
    "restaurant_fry": ("Acceptable", ""), "apartments": ("Acceptable", "Up to 24 units per location."),
    "autobody": ("Refer to underwriter", ""), "landscaping": ("Acceptable", "Annual payroll under $500,000."),
    "electrical": ("Acceptable", "Annual payroll under $500,000."),
    "plumbing": ("Acceptable", "Annual payroll under $500,000."),
    "hvac": ("Acceptable", "Annual payroll under $500,000."), "gc_remodel": ("Acceptable", ""),
    "painting": ("Acceptable", "Annual payroll under $500,000."), "janitorial": ("Acceptable", ""),
    "fitness": ("Prohibited", ""),
})
STONECROP_RULES = {
    2026: {"tiv": 7_500_000, "years": 2, "roof": 20, "deductible": 1_000, "wind": "2%", "gl_low": (2_000_000, 4_000_000)},
    2024: {"tiv": 5_000_000, "years": 3, "roof": 25, "deductible": 500, "wind": "1%", "gl_low": (1_000_000, 2_000_000)},
}

LONGNAME = {"ib": "Ironbridge Casualty Company", "bw": "Bluewick Specialty Insurance",
            "sc": "Stonecrop Mutual Insurance", "cw": "Cumberland Wren Mutual"}


def class_page(d, carrier, key, cid, app, note, limits, extra_lines=(), docs_extra=()):
    _, name, hazard, cond = CLASS[cid]
    short = {"ib": "Ironbridge", "bw": "Bluewick", "sc": "Stonecrop"}[carrier]
    code = f"{carrier.upper()}-{100 + [c[0] for c in CLASSES].index(cid) * 7}"
    d.pb().h2(f"Class: {name}  ({code})")
    app_text = f"{short} appetite for {name.lower()}: {app}."
    if note:
        app_text += " " + note
    d.fact(f"{key}:{cid}:appetite", app_text,
           answer=app_text, keys=[[app.split(" - ")[0].split()[0]]],
           carrier=short, cls=cid, field="appetite", value=app, anchor=f"{short} appetite for {name.lower()}")
    if app.startswith("Prohibited") or app.startswith("Not a target"):
        d.p("Do not submit this class. If the insured has other operations that fit our appetite, submit those "
            "separately and explain the excluded operation in the remarks.")
        d.p("Agents who are unsure whether an operation falls in this class should email the underwriting "
            "mailbox with a short description before spending time on an application.")
        return
    d.h2("Eligibility")
    d.li("The insured has been in business under current ownership for at least "
         f"{extra_lines[0] if extra_lines else 3} years, or the owner has 5 years of experience in the trade.",
         "No more than 2 general liability losses in the past 3 years, and no single loss over $50,000.")
    d.fact(f"{key}:{cid}:condition", f"Condition for this class ({short}): {cond}", answer=cond,
           keys=[], carrier=short, cls=cid, field="condition", anchor=cond[:50])
    if limits:
        occ, agg = limits
        d.fact(f"{key}:{cid}:limits",
               f"Maximum general liability limits for {name.lower()} with {short}: {_limits(occ, agg)}.",
               answer=f"{_limits(occ, agg)}", keys=[[f"${occ:,}", f"{occ // 1_000_000} million",
                                                     f"${occ // 1_000_000}M", f"${occ // 1_000_000} million"]],
               carrier=short, cls=cid, field="limits", value=occ,
               anchor=f"Maximum general liability limits for {name.lower()} with {short}")
    d.h2("Required documents")
    docs = BASE_DOCS + EXTRA_DOCS.get(cid, []) + list(docs_extra)
    d.fact(f"{key}:{cid}:docs", f"To quote {name.lower()}, {short} needs: " + "; ".join(docs) + ".",
           answer="; ".join(docs), keys=[[EXTRA_DOCS[cid][-1].split(" (")[0]]] if EXTRA_DOCS.get(cid) else [],
           carrier=short, cls=cid, field="docs", anchor=f"To quote {name.lower()}, {short} needs")
    d.h2("Referral triggers")
    d.li("Any loss over $25,000 in the past 5 years.", "Operations outside Tennessee, Kentucky, Virginia or "
         "North Carolina.", "Requests for limits above the maximum shown for this class.")
    d.p(f"Underwriting note: {short} reviews {name.lower()} on the quality of housekeeping and the owner's "
        "experience. Photos and a short narrative from the producer describing the operation speed up the quote.")


def ironbridge():
    d = Doc("carriers", "Ironbridge Casualty - Small Commercial Underwriting Guide 2026.pdf",
            "Ironbridge Casualty Company - Small Commercial Underwriting Guide", "2026-02-01",
            header="Ironbridge Casualty Company - Small Commercial Underwriting Guide - Edition 2026.1")
    title_block(d, "Edition 2026.1", extra=["Effective: 2026-02-01. For appointed agents in TN, KY, VA, NC. "
                                            "Not for distribution to insureds."])
    d.h2("1. How to use this guide")
    d.p("This guide tells appointed agents which small commercial risks Ironbridge Casualty Company will write "
        "on its commercial package, general liability and commercial auto programs, the limits available, and "
        "what to submit. Each class of business has its own page. Appetite is shown as Preferred, Acceptable, "
        "Refer to underwriter, or Prohibited.")
    d.fact("ib:authority", "Agents may bind Preferred and Acceptable classes up to $1,000,000 per occurrence / "
           "$2,000,000 aggregate general liability without underwriter approval. Anything marked Refer to "
           "underwriter needs written approval before binding.",
           answer="Agents can bind Preferred and Acceptable classes up to $1M/$2M GL without approval; referred "
           "classes need written underwriter approval first.", keys=[["$1,000,000", "$1M", "1 million"]],
           q=["How much GL can we bind with Ironbridge without asking the underwriter?",
              "what's our binding authority w/ ironbridge"], anchor="Agents may bind Preferred and Acceptable")
    d.p("Higher limits than the class maximum are available only through an Ironbridge umbrella or an approved "
        "excess carrier. Do not quote limits above the class maximum to an insured.")
    d.pb().h2("2. Submission requirements")
    d.p("Every new submission needs a completed and signed commercial application, a supplemental questionnaire "
        "where the class page asks for one, and loss history.")
    d.fact("ib:lossruns", "Loss runs must cover the past 3 years (5 years for auto fleets of 10 or more power "
           "units) and be valued within the last 90 days.",
           answer="3 years of loss runs (5 years for auto fleets of 10+ units), valued within 90 days.",
           keys=[["3 years", "three years"], ["90 days"]],
           q=["How many years of loss runs does Ironbridge want, and how recent?",
              "ironbridge loss runs - how far back"], anchor="Loss runs must cover the past 3 years")
    d.fact("ib:turnaround", "Ironbridge returns quotes within 3 business days for Preferred classes and within "
           "5 business days for referred classes, counted from a complete submission.",
           answer="3 business days for Preferred classes, 5 for referred classes.", keys=[["3 business days",
                                                                                            "three business days"]],
           q=["How long does Ironbridge take to turn around a quote?"], anchor="Ironbridge returns quotes within")
    d.p("Incomplete submissions are returned without review. Use the class page checklist before you send.")
    d.pb().h2("3. Commercial auto")
    d.fact("ib:auto_drivers", "Commercial auto drivers must be at least 21 years old (23 for vehicles over "
           "26,000 lbs gross vehicle weight), with no more than 2 minor violations in 3 years and no major "
           "violation (DUI, reckless driving, leaving the scene) in 5 years.",
           answer="Drivers 21+ (23+ for vehicles over 26,000 lbs), max 2 minor violations in 3 years, no major "
           "violations in 5 years.", keys=[["21"], ["2 minor", "two minor"]],
           q=["What are Ironbridge's driver rules for commercial auto?",
              "can a 22 year old drive a box truck on an ironbridge auto policy"],
           anchor="Commercial auto drivers must be at least 21")
    d.fact("ib:auto_fleet", "Ironbridge writes fleets of up to 25 power units on the small commercial auto "
           "program; larger fleets go to the Ironbridge middle market unit.",
           answer="Up to 25 power units.", keys=[["25"]],
           q=["What's the biggest fleet Ironbridge's small commercial auto program will take?"],
           anchor="Ironbridge writes fleets of up to 25 power units")
    d.p("Motor vehicle reports are ordered by Ironbridge at quote. Agents must not order MVRs on Ironbridge's "
        "account. Hired and non-owned auto coverage can be added to the general liability policy for any "
        "Preferred class.")
    d.pb().h2("4. Property on the package policy")
    d.fact("ib:tiv", "The maximum total insured value for property on an Ironbridge package policy is "
           "$10,000,000 per location. The minimum property deductible is $1,000.",
           answer="$10,000,000 per location; minimum deductible $1,000.", keys=[["$10,000,000", "$10 million",
                                                                                 "$10M", "10 million"]],
           q=["What's the most property value Ironbridge will put on one location?"],
           anchor="The maximum total insured value for property on an Ironbridge")
    d.p("Buildings must be insured to at least 90% of replacement cost using an approved valuation tool. "
        "Roofs older than 20 years settle at actual cash value unless replaced.")
    d.pb().h2("5. Classes never written")
    d.p("Ironbridge does not write: fireworks manufacturing or sales; cannabis or hemp operations; adult "
        "entertainment; demolition contractors; amusement rides; or any risk with prior fraud.")
    d.pb().h2("6. Contacts")
    d.fact("ib:underwriter", "Tennessee small commercial underwriter: Priya Vance, (423) 555-0181, "
           "pvance@ironbridge.example.com. Underwriting mailbox: smallcommercial@ironbridge.example.com.",
           answer="Priya Vance, (423) 555-0181, pvance@ironbridge.example.com.", keys=[["Priya Vance", "Vance"]],
           q=["Who is our underwriter at Ironbridge?", "who do I call at Ironbridge about a referral"],
           anchor="Tennessee small commercial underwriter: Priya Vance")
    d.fact("ib:claims", "Ironbridge 24-hour claims reporting line: (423) 555-0171.",
           answer="(423) 555-0171", keys=[["555-0171"]], q=["What's the Ironbridge claims number?"],
           anchor="Ironbridge 24-hour claims reporting line")
    for cid, _, hazard, _ in CLASSES:
        app, note, limits = ironbridge_row(cid, hazard)
        if cid == "trucking":
            limits = None
        class_page(d, "ib", "ib", cid, app, note, limits)


def bluewick():
    d = Doc("carriers", "Bluewick Specialty - Contractors and Excess Guidelines 2026.pdf",
            "Bluewick Specialty Insurance - Contractors, Hard-to-Place and Excess Guidelines", "2026-03-15",
            header="Bluewick Specialty Insurance - Underwriting Guidelines 2026")
    title_block(d, "BWS-UG-2026", extra=["Effective: 2026-03-15. Supersedes all earlier Bluewick guidelines."])
    d.h2("About Bluewick")
    d.p("Bluewick Specialty Insurance writes excess and umbrella liability, contractors general liability, and "
        "risks that standard carriers decline. Bluewick is strict about a few classes and flexible on many "
        "others; read the class page before submitting.")
    d.fact("bw:never", "Bluewick will not write roofing contractors or any trucking, hauling or delivery "
           "operation, regardless of size or loss history.",
           answer="Roofing contractors and trucking/hauling operations.", keys=[["roof"], ["truck", "haul"]],
           q=["What will Bluewick never write?"], anchor="Bluewick will not write roofing contractors")
    d.pb().h2("Excess and umbrella requirements")
    d.fact("bw:underlying", "Required underlying limits for a Bluewick commercial umbrella: general liability "
           "$1,000,000 / $2,000,000; auto liability $1,000,000 combined single limit; employers liability "
           "$500,000 / $500,000 / $500,000.",
           answer="GL $1M/$2M, auto $1M CSL, employers liability $500k/$500k/$500k.",
           keys=[["$1,000,000", "$1M", "1 million"], ["500,000", "$500k", "500k", "500/500/500"]],
           q=["What underlying limits does Bluewick need for a commercial umbrella?"],
           anchor="Required underlying limits for a Bluewick commercial umbrella")
    d.fact("bw:maxexcess", "The most Bluewick will write in excess or umbrella limits on one insured is "
           "$10,000,000.", answer="$10,000,000", keys=[["$10,000,000", "$10 million", "$10M", "10 million"]],
           q=["How high can Bluewick go on an umbrella?"], anchor="The most Bluewick will write in excess")
    d.fact("bw:minprem", "Minimum premium for a Bluewick commercial umbrella is $2,500; the contractors GL "
           "deductible is $2,500 per occurrence.",
           answer="$2,500 minimum premium; $2,500 GL deductible for contractors.", keys=[["$2,500", "2,500"]],
           q=["What's the minimum premium on a Bluewick umbrella?"], anchor="Minimum premium for a Bluewick")
    d.pb().h2("New ventures")
    d.fact("bw:newventure", "Bluewick accepts new ventures (less than 1 year in business) if the owner has at "
           "least 3 years of experience in the same trade, with a 15% new-venture surcharge.",
           answer="Yes, if the owner has 3+ years in the trade; 15% surcharge.", keys=[["3 years", "three years"],
                                                                                       ["15%"]],
           q=["Will Bluewick take a brand-new contractor business?", "bluewick new venture rules"],
           anchor="Bluewick accepts new ventures")
    d.pb().h2("Contacts")
    d.fact("bw:contact", "Bluewick underwriting for East Tennessee: Marcus Lindqvist, (901) 555-0182, "
           "mlindqvist@bluewick.example.com. Claims: (901) 555-0173.",
           answer="Marcus Lindqvist, (901) 555-0182.", keys=[["Lindqvist"]],
           q=["Who's our Bluewick underwriter?"], anchor="Bluewick underwriting for East Tennessee")
    for cid, _, hazard, _ in CLASSES:
        app, note, limits = bluewick_row(cid, hazard)
        class_page(d, "bw", "bw", cid, app, note, limits, extra_lines=(1,))


def stonecrop(year):
    r = STONECROP_RULES[year]
    rows = STONECROP_2026 if year == 2026 else STONECROP_2024
    eff = "2026-04-01" if year == 2026 else "2024-01-15"
    d = Doc("carriers", f"Stonecrop Mutual - BOP Underwriting Guide {year}.pdf",
            f"Stonecrop Mutual Insurance - Businessowners (BOP) Underwriting Guide {year}", eff,
            header=f"Stonecrop Mutual Insurance - BOP Underwriting Guide - {year} edition")
    key = f"sc{year}"
    title_block(d, f"SMI-BOP-UG-{year}", extra=[f"Effective for new and renewal business on or after {eff}."])
    d.h2("Program overview")
    d.p("The Stonecrop businessowners policy (BOP) packages property and general liability for small "
        "businesses with simple operations. Commercial property is also available on its own for the same "
        "classes.")
    d.fact(f"{key}:tiv", f"Maximum total insured value (building plus contents) per location: "
           f"${r['tiv']:,}.", answer=f"${r['tiv']:,} per location", keys=[[f"${r['tiv']:,}",
                                                                          f"${r['tiv'] / 1e6:g} million",
                                                                          f"${r['tiv'] / 1e6:g}M"]],
           q=["What's the max property value Stonecrop will write on a BOP?", "stonecrop TIV limit?"],
           anchor="Maximum total insured value (building plus contents)")
    d.fact(f"{key}:years", f"Minimum time in business under current ownership: {r['years']} years.",
           answer=f"{r['years']} years", keys=[[f"{r['years']} years", ["two", "three"][r['years'] - 2] + " years"]],
           q=["How long does a business need to be open for Stonecrop to write the BOP?"],
           anchor="Minimum time in business under current ownership")
    d.fact(f"{key}:roof", f"Roofs older than {r['roof']} years are not eligible for replacement cost on the "
           "roof; they are written with an actual cash value roof endorsement.",
           answer=f"Roofs over {r['roof']} years get actual cash value roof coverage.", keys=[[f"{r['roof']}"]],
           q=["How old can a roof be before Stonecrop goes to ACV on it?"],
           anchor="Roofs older than")
    d.fact(f"{key}:deductible", f"Minimum property deductible: ${r['deductible']:,}. Wind and hail deductible: "
           f"{r['wind']} of building value.", answer=f"${r['deductible']:,}; wind/hail {r['wind']}",
           keys=[[f"${r['deductible']:,}", f"{r['deductible']}"], [r['wind']]],
           q=["What's the wind and hail deductible on a Stonecrop BOP?"], anchor="Minimum property deductible")
    if year == 2026:
        d.pb().h2("What changed from the 2024 guide")
        d.p("This edition replaces the 2024 guide in full. The main changes: higher maximum property values; a "
            "shorter time-in-business requirement; a stricter roof age; a 2% wind and hail deductible; contractor "
            "eligibility now measured by revenue instead of payroll; and several classes moved in or out of "
            "appetite. Check each class page; not every change is listed here.")
    d.pb().h2("Contacts")
    d.fact(f"{key}:contact", "Stonecrop small business underwriting: Dana Whitcomb, (865) 555-0183, "
           "dwhitcomb@stonecrop.example.com. Claims: (865) 555-0176.",
           answer="Dana Whitcomb, (865) 555-0183.", keys=[["Whitcomb"]],
           q=["Who is the Stonecrop underwriter?"], anchor="Stonecrop small business underwriting")
    for cid, _, hazard, _ in CLASSES:
        app, note = rows[cid]
        limits = r["gl_low"] if hazard <= 2 else (1_000_000, 2_000_000)
        class_page(d, "sc", key, cid, app, note, limits, extra_lines=(r["years"],))


def cumberland():
    d = Doc("carriers", "Cumberland Wren Mutual - Personal Lines Guidelines 2026.pdf",
            "Cumberland Wren Mutual - Personal Lines Underwriting Guidelines", "2026-01-10",
            header="Cumberland Wren Mutual - Personal Lines Underwriting Guidelines - January 2026")
    title_block(d, "CWM-PL-2026", extra=["Homeowners, personal auto and personal umbrella. Effective 2026-01-10."])
    topics = [
        ("Homeowners: dwelling eligibility", [
            ("cw:ho_age", "Homes built before 1950 require a 4-point inspection (roof, electrical, plumbing, "
             "heating) before binding.", "A 4-point inspection for homes built before 1950.",
             [["4-point", "four-point", "four point"]], ["Does Cumberland Wren need an inspection on an older home?",
                                                          "cumberland wren 1940s house - what do they need"]),
            ("cw:ho_covA", "Maximum dwelling coverage (Coverage A) is $1,500,000; homes above that go to the "
             "Cumberland Wren high-value program.", "$1,500,000", [["$1,500,000", "$1.5 million", "$1.5M",
                                                                    "1.5 million"]],
             ["What's the max dwelling limit Cumberland Wren will write?"]),
        ], "Eligible: owner-occupied one- and two-family dwellings, townhomes and condos. Ineligible: homes in "
           "foreclosure, homes under major renovation, and homes with unrepaired damage."),
        ("Homeowners: roofs", [
            ("cw:ho_roof", "Asphalt shingle roofs older than 15 years are written with an actual cash value roof "
             "settlement; metal roofs qualify for replacement cost up to 40 years old.",
             "Shingle roofs over 15 years go to ACV roof settlement; metal roofs replacement cost up to 40 years.",
             [["15"]], ["When does Cumberland Wren switch a shingle roof to ACV?", "how old can the roof be on a CW home policy"]),
        ], "Roof photos are required for any roof over 10 years old. A roof replacement within the past 12 "
           "months earns the new-roof credit; ask the insured for the invoice."),
        ("Homeowners: swimming pools and trampolines", [
            ("cw:ho_pool", "Pools must be fenced at least 4 feet high with a self-latching gate. Diving boards "
             "and slides are not eligible. Trampolines must have safety netting.",
             "4-foot fence with self-latching gate; no diving boards or slides; trampolines need netting.",
             [["4 feet", "4-foot", "four feet", "4 ft"]], ["What does Cumberland Wren require for a pool?",
                                                           "client has a pool w/ a diving board, ok for CW?"]),
        ], "Above-ground pools follow the same fencing rule unless the ladder can be removed or locked."),
        ("Homeowners: animals", [
            ("cw:ho_dogs", "Any dog with a bite history makes the home ineligible. Cumberland Wren does not use a "
             "breed list.", "Any dog with a bite history makes it ineligible; no breed list.",
             [["bite"]], ["Does Cumberland Wren have a dog breed list?"]),
        ], "Farm animals and exotic animals are not covered under liability. Horses kept on the premises need "
           "the equine liability endorsement."),
        ("Homeowners: prior losses", [
            ("cw:ho_losses", "Ineligible: more than 2 property losses in the past 3 years, or any water damage "
             "loss over $15,000 in the past 3 years.", "No more than 2 losses in 3 years; no water loss over "
             "$15,000 in 3 years.", [["2 ", "two"], ["$15,000", "15,000", "15k"]],
             ["How many prior losses can a homeowner have for Cumberland Wren?"]),
        ], "Losses closed without payment do not count. Weather losses from a declared catastrophe count."),
        ("Homeowners: home rentals and home businesses", [
            ("cw:ho_str", "Short-term rental of the home (such as through a vacation rental site) is allowed for "
             "up to 30 nights per year. Above 30 nights the home is ineligible.", "Up to 30 nights a year.",
             [["30 nights", "30 days", "thirty"]], ["Can a Cumberland Wren homeowner rent their house out on "
                                                    "vacation rental sites?"]),
            ("cw:ho_business", "Home businesses with no customer visits are covered with the home business "
             "endorsement up to $25,000 of business property.", "Covered via home business endorsement, up to "
             "$25,000 business property, if no customer visits.", [["$25,000", "25,000", "25k"]],
             ["Is a home office business covered on a Cumberland Wren home policy?"]),
        ], "Day care in the home is not eligible under any endorsement."),
        ("Homeowners: wood stoves and heating", [
            ("cw:ho_wood", "Wood stoves must be professionally installed and are allowed only as a secondary heat "
             "source.", "Professionally installed, secondary heat only.", [["secondary"]],
             ["Does Cumberland Wren allow wood stoves?"]),
        ], "Space heaters as the primary heat source make the home ineligible. Oil tanks must be above ground."),
        ("Personal auto: drivers", [
            ("cw:au_sr22", "Cumberland Wren does not file SR-22 certificates. Drivers who need an SR-22 must be "
             "placed elsewhere.", "No, Cumberland Wren does not file SR-22s.", [["not", "no", "doesn't",
                                                                                 "does not"]],
             ["Can Cumberland Wren do an SR-22?"]),
            ("cw:au_youth", "Drivers under 25 with a B average or better qualify for the good student discount; "
             "send a report card or transcript each policy term.", "Under 25 with a B average; report card each term.",
             [["B average", "3.0", "B"]], ["What's needed for the good student discount at Cumberland Wren?"]),
        ], "All household members 15 and older must be listed or excluded by name. Excluded drivers need a "
           "signed exclusion form on file."),
        ("Personal auto: vehicles", [
            ("cw:au_vehicles", "Vehicles with salvage or rebuilt titles, and vehicles worth more than $150,000, "
             "are not eligible.", "No salvage/rebuilt titles; nothing worth over $150,000.",
             [["salvage", "rebuilt"]], ["Will Cumberland Wren insure a rebuilt-title car?"]),
            ("cw:au_newcar", "Newly acquired vehicles are covered automatically for 30 days if the insured has "
             "other vehicles on the policy; report the vehicle within that time.", "30 days",
             [["30 days", "thirty days"]], ["How long does a client have to add a new car with Cumberland Wren?"]),
        ], "Business use is allowed for sales calls and commuting. Delivery driving for pay is excluded unless "
           "the rideshare and delivery endorsement is added."),
        ("Personal umbrella", [
            ("cw:um_underlying", "Required underlying limits for a Cumberland Wren personal umbrella: auto "
             "$250,000 / $500,000 bodily injury and $100,000 property damage; homeowners liability $300,000.",
             "Auto 250/500/100 and homeowners liability $300,000.", [["250"], ["300,000", "$300k", "300k"]],
             ["What underlying limits does a Cumberland Wren umbrella need?"]),
            ("cw:um_max", "Personal umbrella limits are available from $1,000,000 to $5,000,000.",
             "$1M to $5M", [["$5,000,000", "$5 million", "$5M", "5 million"]],
             ["What's the biggest personal umbrella Cumberland Wren writes?"]),
        ], "Umbrellas are written only when Cumberland Wren also writes the home and auto."),
        ("Discounts and payment plans", [
            ("cw:disc_multi", "The multi-policy discount for home and auto together is 12% on the homeowners "
             "premium and 8% on the auto premium.", "12% on home, 8% on auto.", [["12%"]],
             ["What's the Cumberland Wren multi-policy discount?"]),
            ("cw:pay_plans", "Payment plans: paid in full, 2-pay, quarterly, or monthly by automatic bank draft. "
             "Monthly plans by mailed check are not offered.", "Paid in full, 2-pay, quarterly, or monthly by "
             "bank draft (no mailed-check monthly).", [["bank draft", "automatic"]],
             ["Can a Cumberland Wren client pay monthly by check?"]),
        ], "A late fee of $10 applies to installments paid after the due date."),
        ("Cancellations", [
            ("cw:cx_nonpay", "Notice of cancellation for nonpayment is mailed at least 10 days before the "
             "cancellation date.", "10 days", [["10 days", "ten days"]],
             ["How much notice does Cumberland Wren give before cancelling for nonpayment?"]),
        ], "Insured-requested cancellations are calculated pro rata. Reinstatement after a nonpayment "
           "cancellation is allowed once per policy term if payment arrives within 15 days of cancellation."),
        ("Contacts", [
            ("cw:contact", "Personal lines underwriting for Tennessee: Holly Brennan, (615) 555-0184. Claims: "
             "(615) 555-0172.", "Holly Brennan, (615) 555-0184.", [["Brennan"]],
             ["Who handles underwriting at Cumberland Wren?"]),
        ], "The agency service center handles billing questions at (615) 555-0185."),
    ]
    for title, facts, extra in topics:
        d.pb().h2(title)
        for fid, text, ans, keys, qs in facts:
            d.fact(fid, text, answer=ans, keys=keys, q=qs, carrier="Cumberland Wren")
        d.p(extra)
        d.p("Underwriting may ask for photos, prior declarations pages or inspection reports at any time before "
            "or after binding. Misrepresentation on the application voids coverage from inception.")


def bulletins():
    d = Doc("carriers", "Ironbridge bulletin 2026-07 - restaurants.pdf",
            "Ironbridge Casualty Company - Agent Bulletin 2026-07: Restaurant changes", "2026-11-01",
            header="Ironbridge Casualty Company - Agent Bulletin 2026-07")
    title_block(d, "Bulletin 2026-07", extra=["Effective for new business on or after 2026-11-01."])
    d.p("This bulletin changes the restaurant class pages in the 2026 Small Commercial Underwriting Guide.")
    d.fact("ibb:liquor", "Restaurants with deep fryers or grills: liquor sales may now be no more than 30% of "
           "revenue (was 40%).", answer="30% of revenue (changed from 40%).", keys=[["30%"]],
           q=["What's Ironbridge's max liquor sales for a fryer restaurant?"], carrier="Ironbridge",
           anchor="liquor sales may now be no more than 30%")
    d.fact("ibb:ul300", "New restaurant submissions must include a UL 300 suppression system inspection report "
           "dated within the last 6 months.", answer="Inspection report within 6 months.",
           keys=[["6 months", "six months"]], carrier="Ironbridge", anchor="inspection report dated within the last 6")
    d.p("Renewals are not affected until their next renewal date after 2026-11-01. Questions go to your "
        "Ironbridge underwriter.")

    d = Doc("carriers", "Cumberland Wren bulletin - teen driver program.pdf",
            "Cumberland Wren Mutual - Agent Bulletin: Teen Driver Monitoring Discount", "2026-08-20",
            header="Cumberland Wren Mutual - Agent Bulletin PL-26-04")
    title_block(d, "PL-26-04")
    d.fact("cwb:teen", "Households with a driver under 21 can enroll in the Cumberland Wren teen driver "
           "monitoring app for a 10% discount on that driver's premium, applied at the next renewal after 90 "
           "days of use.", answer="10% after 90 days of app use, applied at next renewal.",
           keys=[["10%"], ["90 days"]], q=["Is there a Cumberland Wren discount for teen drivers using an app?"],
           carrier="Cumberland Wren", anchor="teen driver monitoring app for a 10% discount")
    d.p("The discount is removed if the app is uninstalled for more than 30 days. Driving data is not used to "
        "surcharge the policy.")

    d = Doc("carriers", "Harrow Vale and Laurel Summit - quick reference.pdf",
            "Harrow Vale and Laurel Summit - Quick Reference", "2025-06-01",
            header="Marlow & Finch - Carrier quick reference (other carriers)")
    title_block(d)
    d.p("We place workers compensation mostly with Harrow Vale Indemnity and professional liability and cyber "
        "with Laurel Summit Assurance. Full guidelines are on each carrier's agent portal.")
    d.fact("hv:paygo", "Harrow Vale offers monthly pay-as-you-go workers compensation billed from the insured's "
           "payroll service, with no down payment.", answer="Yes, monthly pay-as-you-go with no down payment.",
           keys=[["pay-as-you-go", "pay as you go"]], q=["Does Harrow Vale offer pay-as-you-go workers comp?"],
           carrier="Harrow Vale", anchor="Harrow Vale offers monthly pay-as-you-go")
    d.p("Harrow Vale claims: (423) 555-0174. Laurel Summit claims: (615) 555-0175.")


def contacts_sheet():
    d = Doc("carriers", "Carrier contacts and appetite matrix.xlsx", "Carrier contacts and appetite matrix",
            "2025-03-04", kind="xlsx")
    d.sheets = {
        "Contacts": [["Updated: 2025-03-04"], ["Carrier", "Underwriter", "Phone", "Claims line", "Portal"],
                     ["Ironbridge Casualty", "Priya Vance", "(423) 555-0181", "(423) 555-0171", "ironbridge.example.com"],
                     ["Cumberland Wren Mutual", "Holly Brennan", "(615) 555-0184", "(615) 555-0172", "cwren.example.com"],
                     ["Bluewick Specialty", "Marcus Lindqvist", "(901) 555-0182", "(901) 555-0173", "bluewick.example.com"],
                     ["Harrow Vale Indemnity", "Ted Okonkwo", "(423) 555-0186", "(423) 555-0174", "harrowvale.example.com"],
                     ["Laurel Summit Assurance", "Rina Castell", "(615) 555-0187", "(615) 555-0175", "laurelsummit.example.com"],
                     ["Stonecrop Mutual", "Dana Whitcomb", "(865) 555-0183", "(865) 555-0176", "stonecrop.example.com"]],
        "Appetite matrix (2025)": [["Updated: 2025-03-04"], ["Class", "Ironbridge", "Bluewick", "Stonecrop", "Notes"]] + [
            [name, ironbridge_row(cid, hz)[0], bluewick_row(cid, hz)[0], STONECROP_2024[cid][0],
             "Stonecrop max TIV $5M" if cid == "office" else ""] for cid, name, hz, _ in CLASSES],
    }
    from .base import FACTS
    FACTS["hv:contact"] = {"id": "hv:contact", "doc": d.path, "folder": "carriers", "title": d.title,
                           "text": "Harrow Vale Indemnity underwriter Ted Okonkwo (423) 555-0186",
                           "answer": "Ted Okonkwo, (423) 555-0186.", "keys": [["Okonkwo"]],
                           "questions": ["Who is our underwriter at Harrow Vale?"], "anchor": "Ted Okonkwo",
                           "carrier": "Harrow Vale"}


def build():
    ironbridge()
    cumberland()
    bluewick()
    stonecrop(2026)
    stonecrop(2024)
    bulletins()
    contacts_sheet()
