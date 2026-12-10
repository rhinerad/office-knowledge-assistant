"""Employee handbook (all staff), HR folder (restricted) and accounting folder (restricted)."""
from .base import Doc, title_block


def F(fid, text, answer, keys, *q, **meta):
    return ("fact", fid, text, answer, keys, list(q), meta)


def section(d, title, items):
    d.pb().h2(title)
    for it in items:
        if isinstance(it, tuple):
            _, fid, text, answer, keys, qs, meta = it
            d.fact(fid, text, answer=answer, keys=keys, q=qs, **meta)
        else:
            d.p(it)


HANDBOOK = [
    ("Welcome", ["Marlow & Finch has served East Tennessee families and businesses since 2004. This handbook "
                 "explains how we work together. It is not a contract, and the agency may change it with notice.",
                 "If something here is unclear, ask Teresa Okafor, our office manager."]),
    ("Employment at will", ["Employment with the agency is at will. Either you or the agency may end it at any "
                            "time, with or without cause or notice, subject to law."]),
    ("Equal opportunity", ["We hire, pay and promote without regard to race, color, religion, sex, national "
                           "origin, age, disability, genetic information, veteran status or any other protected "
                           "characteristic."]),
    ("Office hours", [F("hb:hours", "The office is open Monday through Friday, 8:00 a.m. to 5:00 p.m. Eastern. "
                        "We close at 12:00 p.m. on the Friday before Memorial Day and the Friday before Labor Day.",
                        "Mon-Fri 8-5; noon close the Friday before Memorial Day and Labor Day.",
                        [["12:00", "noon", "12 p.m.", "12pm"]],
                        "Do we close early before Labor Day?", "what time do we close the friday before memorial day"),
                      "Phones must be covered from 8:00 a.m. to 5:00 p.m. Team leads set lunch coverage."]),
    ("Lunch and breaks", [F("hb:lunch", "Full-time staff take a 60-minute unpaid lunch, scheduled with your team "
                            "lead so the phones stay covered, plus two paid 10-minute breaks.",
                            "60-minute unpaid lunch plus two paid 10-minute breaks.", [["60", "hour"]],
                            "How long is lunch?")]),
    ("Timekeeping", ["Hourly staff record time in the payroll system daily. Overtime must be approved in advance "
                     "by your team lead.", F("hb:ot", "Overtime is paid at 1.5 times the regular rate for hours "
                                              "over 40 in a work week.", "1.5x for hours over 40 a week.",
                                              [["1.5", "time and a half"]], "How is overtime paid?")]),
    ("Working from home", [F("hb:remote", "After 90 days of employment, account managers may work from home one "
                             "day a week with their team lead's approval. Front desk roles are on site.",
                             "After 90 days, one day a week with team lead approval; front desk is on site.",
                             [["one day", "1 day"], ["90 days"]], "Can I work from home?",
                             "am I allowed to WFH on fridays")]),
    ("Dress code", [F("hb:dress", "Business casual Monday through Thursday. Jeans are fine on Fridays unless you "
                      "have a client meeting.", "Business casual; jeans on Fridays unless meeting clients.",
                      [["Friday"]], "Can I wear jeans to work?")]),
    ("Paid time off", [F("hb:pto", "Paid time off (PTO) accrues each pay period: 10 days a year in your first 2 "
                         "years, 15 days a year in years 3 through 5, and 20 days a year after 5 years.",
                         "10 days (years 0-2), 15 (years 3-5), 20 (after 5 years).", [["15"]],
                         "How much PTO do I get after three years?", "how many vacation days in year 4"),
                       F("hb:carry", "You may carry over up to 5 unused PTO days into the next year. Anything "
                         "above 5 days is lost on January 1.", "Up to 5 days.", [["5 days", "five days"]],
                         "How many PTO days can roll over?"),
                       "Request PTO at least two weeks ahead for anything longer than two days."]),
    ("Sick leave", [F("hb:sick", "Staff receive 5 paid sick days a year, separate from PTO. Sick days do not "
                      "carry over.", "5 paid sick days, separate from PTO, no carryover.", [["5", "five"]],
                      "Are sick days separate from vacation?")]),
    ("Holidays", [F("hb:holidays", "The office is closed on federal holidays. When a holiday falls on a Saturday "
                    "we close the Friday before; when it falls on a Sunday we close the Monday after.",
                    "Federal holidays; Saturday holidays observed Friday, Sunday holidays observed Monday.",
                    [["Friday"], ["Monday"]], "If July 4th is on a Saturday, are we closed Friday?")]),
    ("Bereavement leave", [F("hb:bereave", "Up to 3 paid days for the death of an immediate family member "
                             "(spouse, child, parent, sibling, grandparent, or in-law).", "Up to 3 paid days.",
                             [["3", "three"]], "How much bereavement leave do we get?")]),
    ("Jury duty", [F("hb:jury", "The agency pays your regular wages for up to 10 days of jury duty a year. Bring "
                     "the court's attendance record to Teresa Okafor.", "Up to 10 days paid.",
                     [["10 days", "ten days"]], "Do I get paid for jury duty?")]),
    ("Parental leave", [F("hb:parental", "Employees with one year of service receive 4 weeks of paid parental "
                          "leave after the birth or adoption of a child.", "4 weeks paid after one year of service.",
                          [["4 weeks", "four weeks"]], "Do we have paid parental leave?")]),
    ("Insurance licensing", [F("hb:license", "Staff in licensed roles must earn a Tennessee property and casualty "
                               "license within 90 days of hire. The agency pays for one pre-licensing course and "
                               "the first exam attempt.", "Within 90 days; agency pays one course and the first "
                               "exam attempt.", [["90 days"]], "How long do I have to get licensed?",
                               "does the agency pay if I fail the license exam"),
                             F("hb:ce", "The agency reimburses continuing education course fees up to $300 per "
                               "two-year license period.", "Up to $300 per two-year period.", [["$300", "300"]],
                               "Will the agency pay for my CE classes?")]),
    ("Confidentiality", ["Client information is confidential. Do not discuss clients outside work, and follow "
                         "SOP-22 Customer Data and Privacy."]),
    ("Email and coverage promises", [F("hb:email", "Never promise coverage, bind coverage or quote a price by "
                                       "email. Drafts written with AI tools are drafts only; a licensed person "
                                       "reviews and sends.", "Never by email; AI drafts are drafts and a licensed "
                                       "person sends.", [["licensed"]], "Can I confirm coverage to a client by email?")]),
    ("Computers and passwords", [F("hb:pw", "Passwords must be at least 14 characters. Multi-factor sign-in is "
                                   "required for email and the AMS. Screens lock after 5 minutes.",
                                   "At least 14 characters, MFA required, screen locks after 5 minutes.",
                                   [["14"]], "How long does my password have to be?"),
                                 "Do not install software. Ask Teresa Okafor for anything you need."]),
    ("Social media", ["Do not post about clients, claims or carriers. Only Kayla Ingram posts on the agency's "
                      "accounts."]),
    ("Gifts from carriers and vendors", [F("hb:gifts", "You may accept gifts from carriers or vendors worth up to "
                                           "$75 per person per year. Report anything larger to Diane Marlow.",
                                           "Up to $75 per year; report larger gifts to Diane.", [["$75", "75"]],
                                           "Can I keep a gift card a carrier rep gave me?")]),
    ("Parking", [F("hb:parking", "Staff park in the rear lot. The front row by the entrance is for clients.",
                   "The rear lot.", [["rear"]], "Where do employees park?")]),
    ("Mileage and expenses", [F("hb:expense", "Submit mileage and expense reports within 30 days with receipts. "
                                "Mileage is paid at the agency's posted rate.", "Within 30 days with receipts.",
                                [["30 days"]], "How long do I have to turn in mileage?")]),
    ("Bad weather", [F("hb:weather", "If Harlow Springs city schools close for snow or ice, the office opens at "
                       "10:00 a.m. Teresa Okafor sends the decision by group text by 6:30 a.m.",
                       "Opens at 10:00 a.m.; text by 6:30 a.m.", [["10:00", "10 a.m.", "10am"]],
                       "What happens if it snows?")]),
    ("Workplace safety", ["Report any injury at work to Teresa Okafor the same day, even if it seems minor. The "
                          "first-aid kit is in the break room and the fire extinguishers are by each exit."]),
    ("Harassment", ["Harassment of any kind is not tolerated. Report it to Teresa Okafor or Diane Marlow. "
                    "Retaliation against anyone who reports in good faith is prohibited."]),
    ("Drug-free workplace", ["Working under the influence of alcohol or illegal drugs is prohibited."]),
    ("Outside employment", [F("hb:outside", "Outside jobs are allowed if they don't compete with the agency. "
                              "Selling insurance for another agency is not allowed.", "Allowed unless it competes; "
                              "no selling insurance for another agency.", [["compete", "another agency"]],
                              "Can I have a second job?")]),
    ("Employee referrals", [F("hb:referral", "If someone you refer is hired and stays 90 days, you receive a $500 "
                              "referral bonus.", "$500 after 90 days.", [["$500", "500"]],
                              "Is there a bonus for referring someone we hire?")]),
    ("Performance reviews", ["Everyone has a review once a year. Details are in the HR folder; ask your manager."]),
    ("Leaving the agency", [F("hb:notice", "Please give at least 2 weeks' notice. Return keys, badge and laptop "
                              "on your last day.", "At least 2 weeks.", [["2 weeks", "two weeks"]],
                              "How much notice should I give if I quit?")]),
    ("Acknowledgment", ["I have read this handbook and understand it is not a contract. Signature and date are "
                        "collected by Teresa Okafor during onboarding."]),
]


def build():
    d = Doc("handbook", "Employee Handbook 2026.pdf", "Employee Handbook", "2026-01-05",
            header="Marlow & Finch Insurance Agency - Employee Handbook - January 2026")
    title_block(d, "HB-2026", "Teresa Okafor")
    d.p("Contents: " + "; ".join(t for t, _ in HANDBOOK) + ".")
    for title, items in HANDBOOK:
        section(d, title, items)

    d = Doc("handbook", "Benefits overview 2026.pdf", "Benefits overview 2026", "2025-11-20")
    title_block(d, "HB-BEN-2026", "Teresa Okafor")
    section(d, "Health insurance", [F("ben:health", "The agency pays 80% of the employee-only premium for the "
                                      "group health plan; employees pay 20% plus any dependent cost.",
                                      "80% of employee-only premium.", [["80%"]],
                                      "How much of my health insurance does the agency pay?"),
                                    "Coverage starts on the first of the month after 30 days of employment."])
    section(d, "Retirement plan", [F("ben:401k", "The agency matches 100% of your 401(k) contributions up to 4% "
                                     "of pay, after 6 months of service.", "100% match up to 4% after 6 months.",
                                     [["4%"]], "What's the 401k match?")])
    section(d, "Other benefits", ["Dental and vision plans are available at employee cost. Life insurance of "
                                  "one year's salary is provided at no cost."])

    d = Doc("handbook", "IT and acceptable use policy.pdf", "IT and Acceptable Use Policy", "2025-10-06")
    title_block(d, "HB-IT", "Teresa Okafor")
    section(d, "Using agency computers", ["Agency computers are for agency work. Light personal use at lunch is "
                                          "fine. Nothing private is stored on agency computers.",
                                          F("it:usb", "USB drives are blocked on all agency computers. Ask Teresa "
                                            "Okafor if you need to move a file.", "Blocked; ask Teresa Okafor.",
                                            [["blocked"]], "Why won't my USB stick work?")])
    section(d, "Phishing", [F("it:phish", "Forward suspicious emails as attachments to "
                              "security@marlowfinch.example.com and delete them. Never click links in unexpected "
                              "payment or password emails.", "Forward to security@ and delete.", [["security@"]],
                              "What should I do with a phishing email?")])
    section(d, "AI tools", [F("it:ai", "Only the agency's approved AI tools may be used with client information. "
                              "The office knowledge assistant runs on a computer in the office, and client data "
                              "is not sent to outside AI services.", "Only approved tools; the knowledge assistant "
                              "runs in the office.", [["approved"]], "Can I paste client info into a public AI "
                              "chatbot?")])

    hr()
    accounting()


def hr():
    d = Doc("hr", "Pay bands 2026.pdf", "Pay bands 2026 (confidential)", "2026-01-12",
            header="CONFIDENTIAL - HR - Pay bands 2026")
    title_block(d, "HR-PAY-2026", "Teresa Okafor", ["Restricted: Diane Marlow and Teresa Okafor only."])
    section(d, "Salary ranges", [
        F("hr:band_csr", "Account manager (CSR): $41,500 to $52,000 a year, depending on license and experience.",
          "$41,500 to $52,000.", [["41,500", "41.5"], ["52,000", "52k"]], "What's the pay range for a CSR?",
          restricted=True),
        F("hr:band_front", "Receptionist and front desk: $33,800 to $38,500 a year.", "$33,800 to $38,500.",
          [["33,800"]], "What do we pay receptionists?", restricted=True),
        F("hr:band_cert", "Certificates and service assistant: $37,000 to $43,000 a year.", "$37,000 to $43,000.",
          [["37,000"]], restricted=True),
        "Producers are paid a base salary plus commission under their producer agreement."])
    section(d, "Raises", [F("hr:merit", "The 2026 merit increase pool is 3.5% of payroll. Raises take effect on "
                            "the first pay period in March.", "3.5% pool, effective first pay period in March.",
                            [["3.5%"]], "How big is the raise pool this year?", "when do raises kick in",
                            restricted=True)])

    d = Doc("hr", "Performance review process.pdf", "Performance review process", "2025-12-01",
            header="CONFIDENTIAL - HR - Performance review process")
    title_block(d, "HR-REV", "Teresa Okafor", ["Restricted: Diane Marlow and Teresa Okafor only."])
    section(d, "Rating scale", [F("hr:scale", "Reviews use a 1 to 5 scale. A rating of 2 or lower requires a "
                                  "written improvement plan for 60 days.", "1-5 scale; 2 or lower means a 60-day "
                                  "improvement plan.", [["60"]], "What happens if someone gets a 2 on their review?",
                                  restricted=True)])
    section(d, "Schedule", [F("hr:when", "Annual reviews are held in January. New hires also get a 90-day review.",
                              "January, plus a 90-day review for new hires.", [["January"]],
                              "When are annual reviews done?", restricted=True)])

    d = Doc("hr", "Retention bonus plan.pdf", "Account manager retention bonus plan", "2026-01-12",
            header="CONFIDENTIAL - HR - Retention bonus plan")
    title_block(d, "HR-BON", "Diane Marlow", ["Restricted: Diane Marlow and Teresa Okafor only."])
    section(d, "How the bonus works", [F("hr:bonus", "Account managers earn a bonus of $1,500 if their book's "
                                         "client retention is 92% or higher for the calendar year, paid in "
                                         "February.", "$1,500 at 92%+ retention, paid in February.",
                                         [["92%"], ["1,500"]], "How does the account manager bonus work?",
                                         restricted=True)])

    d = Doc("hr", "Disciplinary procedure.pdf", "Disciplinary procedure", "2024-07-01",
            header="CONFIDENTIAL - HR - Disciplinary procedure")
    title_block(d, "HR-DIS", "Teresa Okafor", ["Restricted: Diane Marlow and Teresa Okafor only."])
    section(d, "Steps", [F("hr:steps", "The usual steps are a documented verbal warning, a written warning, then "
                           "a final written warning before termination. Serious misconduct can skip steps.",
                           "Verbal warning, written warning, final written warning, then termination.",
                           [["written warning"]], "What's the discipline process?", restricted=True)])

    d = Doc("hr", "Hiring checklist.pdf", "Hiring checklist", "2025-03-17",
            header="CONFIDENTIAL - HR - Hiring checklist")
    title_block(d, "HR-HIRE", "Teresa Okafor", ["Restricted: Diane Marlow and Teresa Okafor only."])
    section(d, "Before an offer", [F("hr:bgcheck", "All finalists get a background check and a credit check "
                                     "before an offer, because insurance licensing requires it.",
                                     "Background and credit check before any offer.", [["credit"]],
                                     "Do we run credit checks on new hires?", restricted=True)])

    d = Doc("hr", "2027 review calendar.xlsx", "2027 review calendar", "2026-11-30", kind="xlsx")
    d.sheets = {"Reviews 2027": [["Updated: 2026-11-30"], ["Employee", "Role", "Reviewer", "Review month"]] + [
        [n, r, "Teresa Okafor" if n not in ("Teresa Okafor", "Roy Finch") else "Diane Marlow", "January 2027"]
        for n, r in [("Roy Finch", "Partner"), ("Teresa Okafor", "Office manager"), ("Calvin Brandt", "Producer"),
                     ("Monica Ruelas", "Account manager"), ("Jared Pickett", "Account manager"),
                     ("Lena Hutchins", "Certificates"), ("Sofia Delgado", "Producer"),
                     ("Grant Whitley", "Account manager"), ("Patrice Nolan", "Account manager"),
                     ("Evan Sorensen", "Claims advocate"), ("Marisol Tate", "Receptionist"),
                     ("Owen Brightwater", "Accounting clerk"), ("Kayla Ingram", "Marketing")]]}


def accounting():
    rows = [["Carrier", "Line", "New business %", "Renewal %"],
            ["Ironbridge Casualty", "Commercial package / GL", "15", "12.5"],
            ["Ironbridge Casualty", "Commercial auto", "12.5", "10"],
            ["Cumberland Wren", "Homeowners", "15", "15"],
            ["Cumberland Wren", "Personal auto", "12", "10"],
            ["Bluewick Specialty", "Excess / contractors GL", "12.5", "10"],
            ["Stonecrop Mutual", "BOP / property", "17.5", "15"],
            ["Harrow Vale", "Workers compensation", "8", "8"],
            ["Laurel Summit", "Professional liability / cyber", "15", "12.5"]]
    d = Doc("accounting", "Commission schedule 2026.xlsx", "Commission schedule 2026", "2026-01-08", kind="xlsx")
    d.sheets = {"Commission 2026": [["Updated: 2026-01-08"]] + rows,
                "Producer split": [["Item", "Producer share of agency commission"],
                                   ["New business", "40%"], ["Renewals", "25%"], ["House accounts", "0%"]]}
    from .base import FACTS
    FACTS["acct:stonecrop_new"] = {"id": "acct:stonecrop_new", "doc": d.path, "folder": "accounting",
                                   "title": d.title, "text": "Stonecrop Mutual BOP / property new business 17.5",
                                   "answer": "17.5% new business, 15% renewal.", "keys": [["17.5"]],
                                   "questions": ["What commission do we get from Stonecrop on new BOPs?"],
                                   "anchor": "Stonecrop Mutual", "restricted": True}
    FACTS["acct:ib_gl"] = {"id": "acct:ib_gl", "doc": d.path, "folder": "accounting", "title": d.title,
                           "text": "Ironbridge Casualty Commercial package / GL 15 12.5",
                           "answer": "15% new business, 12.5% renewal.", "keys": [["12.5"]],
                           "questions": ["What's the Ironbridge renewal commission on GL?"],
                           "anchor": "Ironbridge Casualty", "restricted": True}
    FACTS["acct:split"] = {"id": "acct:split", "doc": d.path, "folder": "accounting", "title": d.title,
                           "text": "Producer split new business 40% renewals 25%",
                           "answer": "40% of agency commission on new business, 25% on renewals.",
                           "keys": [["40%"], ["25%"]], "questions": ["What's the producer commission split?"],
                           "anchor": "Producer split", "restricted": True}

    d = Doc("accounting", "Agency fee schedule.pdf", "Agency fee schedule", "2025-07-07",
            header="CONFIDENTIAL - Accounting - Agency fee schedule")
    title_block(d, "ACC-FEE", "Owen Brightwater", ["Restricted: owners, office manager and accounting."])
    section(d, "Fees", [F("acct:brokerfee", "Commercial broker fee: $150 per new commercial policy, disclosed to "
                          "the client in writing before binding. No broker fee on renewals or personal lines.",
                          "$150 per new commercial policy, disclosed in writing; none on renewals or personal.",
                          [["$150", "150"]], "What broker fee do we charge on new commercial policies?",
                          restricted=True),
                        F("acct:nsf", "Returned check fee: $35.", "$35.", [["$35", "35"]],
                          "What's our returned check fee?", restricted=True)])

    d = Doc("accounting", "Contingency and profit-sharing summary 2026.pdf",
            "Carrier contingency and profit-sharing summary 2026", "2026-02-15",
            header="CONFIDENTIAL - Accounting - Contingency summary")
    title_block(d, "ACC-CONT", "Diane Marlow", ["Restricted: owners, office manager and accounting."])
    section(d, "Ironbridge", [F("acct:ib_cont", "Ironbridge pays a contingency bonus of up to 4% of written "
                                "premium if the agency's loss ratio is under 50% and written premium grows at "
                                "least 5%.", "Up to 4% if loss ratio under 50% and growth of 5%+.",
                                [["4%"], ["50%"]], "How does the Ironbridge contingency bonus work?",
                                restricted=True)])
    section(d, "Stonecrop", [F("acct:sc_cont", "Stonecrop pays 2% of earned premium when the loss ratio is under "
                               "45%.", "2% when loss ratio under 45%.", [["45%"]],
                               "What's the Stonecrop profit sharing deal?", restricted=True)])

    d = Doc("accounting", "Premium trust account procedure.pdf", "Premium trust account procedure", "2025-07-07",
            header="CONFIDENTIAL - Accounting - Premium trust account")
    title_block(d, "ACC-TRUST", "Owen Brightwater", ["Restricted: owners, office manager and accounting."])
    section(d, "Reconciliation", [F("acct:recon", "The premium trust account is reconciled by the 10th of each "
                                    "month and reviewed by Teresa Okafor.", "By the 10th; reviewed by Teresa.",
                                    [["10th"]], "When is the trust account reconciled?", restricted=True),
                                  "Carrier remittances for agency-billed policies are paid by the 15th."])
