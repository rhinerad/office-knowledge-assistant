"""More documents: an Ironbridge commercial auto program guide, a Stonecrop construction guide, a new-hire
workbook and more training guides."""
from .base import Doc, title_block
from .procedures import GUIDES, training as _unused  # noqa: F401

VEHICLES = [
    ("Private passenger vehicles (cars, SUVs, minivans)", "Preferred", "No special requirements.", None),
    ("Pickup trucks and cargo vans up to 10,000 lbs", "Preferred", "Ladders and tool racks are fine.", None),
    ("Box trucks 10,001 to 26,000 lbs", "Acceptable", "Drivers at least 21 with 2 years of driving experience.",
     None),
    ("Trucks over 26,000 lbs", "Refer to underwriter", "Drivers at least 23. Radius 200 miles or less.", None),
    ("Dump trucks", "Refer to underwriter", "No more than 3 dump trucks per insured.", ("ibauto:dump",
     "Ironbridge limits dump trucks to no more than 3 per insured, and they must be referred.",
     "No more than 3 per insured, referred to the underwriter.", [["3", "three"]],
     ["How many dump trucks will Ironbridge insure for one client?"])),
    ("Tow trucks and wreckers", "Prohibited", "Ironbridge does not write tow trucks.", ("ibauto:tow",
     "Tow trucks and wreckers are prohibited on the Ironbridge commercial auto program.", "Prohibited.",
     [["prohibit", "not", "no"]], ["Can Ironbridge insure a tow truck?"])),
    ("Food trucks", "Acceptable", "Propane systems must be inspected yearly; no deep fryers on the truck.",
     ("ibauto:food", "Food trucks are Acceptable with Ironbridge if the propane system is inspected every year "
      "and there are no deep fryers on the truck.", "Acceptable with yearly propane inspection and no fryers.",
      [["propane"]], ["Will Ironbridge write a food truck?"])),
    ("Buses and passenger vans over 15 passengers", "Prohibited", "Not written.", None),
    ("Utility and landscape trailers", "Preferred", "Trailers under 2,000 lbs are covered automatically when "
     "attached to a covered vehicle.", ("ibauto:trailer", "Utility trailers under 2,000 lbs are covered "
                                        "automatically while attached to a covered vehicle; heavier trailers "
                                        "must be scheduled.", "Under 2,000 lbs automatic when attached; heavier "
                                        "must be scheduled.", [["2,000"]],
                                        ["Does a landscaper's trailer need to be listed on the Ironbridge auto?"])),
    ("Vehicles used for ride-share or delivery apps", "Prohibited", "Not written on commercial auto.", None),
    ("Emergency vehicles", "Prohibited", "Ambulances, fire apparatus and police vehicles are not written.", None),
    ("Mobile equipment with plates", "Refer to underwriter", "Describe the equipment and road use.", None),
    ("Antique and classic vehicles owned by a business", "Refer to underwriter", "Agreed value requires an "
     "appraisal.", None),
    ("Leased and rented vehicles", "Acceptable", "Show the lessor as loss payee and additional insured.", None),
]

CONSTRUCTION = [
    ("Frame (wood frame)", "Eligible up to 3 stories. Buildings over 50 years old need a 4-point inspection.",
     ("scc:frame", "Frame buildings are eligible for the Stonecrop BOP up to 3 stories; frame buildings over 50 "
      "years old need a 4-point inspection.", "Up to 3 stories; over 50 years old needs a 4-point inspection.",
      [["3 stories", "three stories"]], ["How tall can a wood frame building be for a Stonecrop BOP?"])),
    ("Joisted masonry", "Eligible up to 4 stories.", None),
    ("Non-combustible (metal buildings)", "Eligible. Metal buildings with spray-foam insulation must be referred.",
     None),
    ("Masonry non-combustible", "Eligible with no story limit for BOP classes.", None),
    ("Fire resistive", "Eligible with no story limit.", None),
    ("Mixed construction", "Rate on the weaker construction type.", None),
]

MORE_GUIDES = [
    ("Commercial crime and employee dishonesty", [
        "Crime insurance covers theft of money and property by employees, forgery, and some kinds of computer "
        "fraud.", "Janitorial and cleaning companies often need a crime bond because clients require it.",
        "Social engineering fraud, where an employee is tricked into wiring money, is often a separate, small "
        "limit.", "Most policies require the theft to be discovered within a set time after it happens."]),
    ("Inland marine and contractors equipment", [
        "Inland marine covers property that moves: tools, equipment, and goods in transit.",
        "Contractors equipment coverage is usually scheduled for items over a set value, with a blanket limit for "
        "small tools.", "Theft from an unlocked vehicle is a common exclusion; read the conditions with the "
        "client.", "Installation floaters cover materials a contractor is installing until the job is accepted."]),
    ("Liquor liability", [
        "Liquor liability covers injury caused by an intoxicated person the business served.",
        "General liability excludes this for businesses that sell or serve alcohol, so bars and many restaurants "
        "need it separately.", "Host liquor liability covers businesses that serve alcohol at events but do not "
        "sell it.", "Carriers look at the share of revenue from alcohol and closing time."]),
    ("Builders risk", [
        "Builders risk covers a building while it is under construction or renovation.",
        "It is usually written for the length of the project, and ends when the building is occupied.",
        "Theft of materials and wind damage during construction are the most common claims.",
        "The owner or the contractor may buy it; the contract says who."]),
    ("Employment practices liability", [
        "Employment practices liability covers claims by employees for discrimination, harassment and wrongful "
        "termination.", "It is usually claims-made and often includes a separate retention (deductible).",
        "Small businesses are sued more often than owners expect; even a claim with no merit costs money to "
        "defend.", "Carriers ask about employee handbooks and HR practices on the application."]),
    ("Commercial umbrella versus excess", [
        "An umbrella can broaden coverage beyond the underlying policies in some cases; a follow-form excess "
        "policy only adds limits on the same terms.", "Both need the underlying limits the carrier requires.",
        "Contracts often require a certain total limit, such as $5,000,000, which an umbrella can provide.",
        "Check that the umbrella lists every underlying policy, including auto and employers liability."]),
    ("Business income and extra expense", [
        "Business income coverage replaces lost net income and pays continuing expenses, such as payroll and "
        "rent, while a business is closed after covered property damage.",
        "Extra expense pays the added cost of staying open, such as renting a temporary location.",
        "Most policies have a waiting period of 72 hours before business income starts to pay.",
        "Choosing the limit takes a worksheet: annual revenue, expenses that continue, and how long rebuilding "
        "would take."]),
    ("Valuables and scheduled personal property", [
        "Homeowners policies have low limits for theft of jewelry, watches, firearms and collectibles.",
        "Scheduling an item lists it on the policy at an agreed value, usually with no deductible.",
        "Carriers ask for an appraisal or a receipt dated within the last few years.",
        "Remind clients to update appraisals, since values change."]),
]


def build():
    d = Doc("carriers", "Ironbridge Casualty - Commercial Auto Program Guide 2026.pdf",
            "Ironbridge Casualty Company - Commercial Auto Program Guide", "2026-02-01",
            header="Ironbridge Casualty Company - Commercial Auto Program Guide - 2026")
    title_block(d, "IBC-CA-2026", extra=["Effective: 2026-02-01. Read with section 3 of the Small Commercial "
                                         "Underwriting Guide."])
    d.p("This guide shows which vehicle types Ironbridge writes on its small commercial auto program, what each "
        "needs, and the most common reasons for a decline. Each vehicle type has its own page.")
    d.pb().h2("Coverage options")
    d.fact("ibauto:umuim", "Uninsured and underinsured motorist coverage is offered at limits equal to the "
           "liability limit; lower limits need a signed rejection form.",
           answer="Offered equal to the liability limit; lower limits need a signed rejection form.",
           keys=[["rejection"]], q=["What does Ironbridge need if a client wants lower uninsured motorist limits?"],
           anchor="Uninsured and underinsured motorist coverage is offered")
    d.p("Physical damage deductibles start at $500 for comprehensive and $1,000 for collision. Rental "
        "reimbursement and towing can be added to private passenger types.")
    for name, app, note, fact in VEHICLES:
        d.pb().h2(f"Vehicle type: {name}")
        d.p(f"Ironbridge appetite: {app}. {note}")
        if fact:
            fid, text, ans, keys, qs = fact
            d.fact(fid, text, answer=ans, keys=keys, q=qs, carrier="Ironbridge")
        d.p("Underwriting looks at driver records first, then vehicle use and radius. Provide garaging addresses "
            "for every vehicle and the main use (service, retail delivery, commercial).")
        d.p("Decline reasons we see most often: drivers with recent major violations, vehicles garaged out of "
            "state, and undisclosed for-hire use.")

    d = Doc("carriers", "Stonecrop Mutual - Construction and Protection Guide 2026.pdf",
            "Stonecrop Mutual Insurance - Construction and Protection Guide", "2026-04-01",
            header="Stonecrop Mutual Insurance - Construction and Protection Guide 2026")
    title_block(d, "SMI-CP-2026", extra=["Companion to the 2026 BOP Underwriting Guide."])
    d.p("Use this guide to decide whether a building's construction and fire protection fit the Stonecrop BOP.")
    for name, text, fact in CONSTRUCTION:
        d.pb().h2(f"Construction: {name}")
        d.p(text)
        if fact:
            fid, t, ans, keys, qs = fact
            d.fact(fid, t, answer=ans, keys=keys, q=qs, carrier="Stonecrop")
        d.p("Report updates to roof, wiring, plumbing and heating with years. Photos of the electrical panel help "
            "with older buildings.")
    d.pb().h2("Fire protection")
    d.fact("scc:hydrant", "Buildings must be within 1,000 feet of a fire hydrant and 5 road miles of a "
           "responding fire station.", answer="Within 1,000 feet of a hydrant and 5 road miles of a fire station.",
           keys=[["1,000 feet"]], q=["How close does a building need to be to a hydrant for Stonecrop?"],
           carrier="Stonecrop", anchor="within 1,000 feet of a fire hydrant")
    d.p("Sprinklered buildings receive a credit. Monitored fire alarms are required for restaurants.")
    d.pb().h2("Vacancy")
    d.fact("scc:vacant", "Buildings more than 30% vacant are not eligible for the BOP.",
           answer="Not eligible if more than 30% vacant.", keys=[["30%"]],
           q=["Can Stonecrop write a strip center that's half empty?"], carrier="Stonecrop",
           anchor="more than 30% vacant")

    d = Doc("procedures", "New hire training workbook.pdf", "New hire training workbook", "2025-08-25",
            header="Marlow & Finch - New hire training workbook")
    title_block(d, "TRN-NH", "Teresa Okafor")
    weeks = [
        ("Week 1: Getting to know the office", [
            ("nh:shadow", "Every new hire spends their first 2 days shadowing the front desk to learn the phones and "
             "mail intake.", "2 days shadowing the front desk.", [["2 days", "two days"]],
             ["What do new hires do their first couple days?"]),
            "Meet each team lead. Read the Employee Handbook and sign the acknowledgment.",
            "Get your AMS login and set up multi-factor sign-in with Teresa Okafor."]),
        ("Week 2: The AMS and documents", [
            "Practice searching clients, adding activities and attaching documents in the AMS training database.",
            "Read SOP-11 Mail and Fax Intake and SOP-12 Scanning and Naming Documents.",
            "Exercise: name ten sample documents using the naming standard."]),
        ("Week 3: Your team's procedures", [
            "Commercial team: read SOP-01, SOP-03, SOP-07, SOP-08 and SOP-25.",
            "Personal team: read SOP-04, SOP-05, SOP-09, SOP-10 and SOP-19.",
            ("nh:mentor", "Each new hire is paired with a mentor from their team for the first 90 days.",
             "A mentor from their team for 90 days.", [["mentor"]], ["Do new hires get a mentor?"])]),
        ("Week 4: Carriers and coverage", [
            "Read the coverage basics training guides for your line of business.",
            "Sit in on two client calls with your mentor and write a summary of each.",
            "Quiz: your mentor checks ten answers from the carrier guidelines."]),
    ]
    for title, items in weeks:
        d.pb().h2(title)
        for it in items:
            if isinstance(it, tuple):
                fid, text, ans, keys, qs = it
                d.fact(fid, text, answer=ans, keys=keys, q=qs)
            else:
                d.p(it)
        d.p("Notes:")
        d.p("_______________________________________________________________")
        d.p("_______________________________________________________________")
    d.pb().h2("Sign-off")
    d.p("Mentor and team lead sign when all four weeks are complete. Bring the signed workbook to Teresa Okafor.")

    from .base import Doc as _D  # noqa: F401
    for i, (topic, paras) in enumerate(MORE_GUIDES, len(GUIDES) + 1):
        d = Doc("procedures", f"Training {i:02d} - Coverage basics - {topic}.pdf",
                f"Training guide: Coverage basics - {topic}", "2025-02-10",
                header=f"Marlow & Finch - Training guide - {topic}")
        title_block(d, f"TRN-{i:02d}", "Sofia Delgado and Roy Finch")
        d.p("This guide explains ideas in plain language for new staff; the policy wording always controls.")
        for j, para in enumerate(paras):
            if j % 2 == 0:
                d.pb().h2(f"Part {j // 2 + 1}")
            d.p(para)
            d.p("Think about which of our clients this applies to, and how you would explain it to them in one "
                "sentence.")
        d.pb().h2("Check your understanding")
        d.li("Explain this coverage to a coworker in two sentences.", "Name one client who needs it and why.")
