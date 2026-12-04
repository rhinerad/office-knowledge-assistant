"""The messy sources real offices have: a scanned memo, a faxed bulletin, meeting notes, a forwarded email chain
and intranet pages."""
from .base import FACTS, Doc


def _fact(d, fid, text, answer, keys, q=(), anchor=None, **meta):
    FACTS[fid] = {"id": fid, "doc": d.path, "folder": d.folder, "title": d.title, "text": text, "answer": answer,
                  "keys": keys, "questions": list(q), "anchor": anchor or text[:40], **meta}


def build():
    d = Doc("procedures", "Memo 2026-09-15 waiver certs (scan).png", "Memo: review of waiver of subrogation "
            "certificates", "2026-09-15", kind="scan")
    d.scan_lines = [
        "MARLOW & FINCH INSURANCE AGENCY", "INTERNAL MEMO", "",
        "Date: September 15, 2026", "To: Commercial team", "From: Teresa Okafor, Office Manager",
        "Re: Certificates with waiver of subrogation", "",
        "Effective October 1, 2026, every certificate that shows a waiver",
        "of subrogation or primary and non-contributory wording must be",
        "reviewed by Monica Ruelas before it is sent. If Monica is out,",
        "Jared Pickett reviews it.", "",
        "This follows a contract dispute in August where a certificate",
        "showed a waiver the policy did not include.", "",
        "SOP-01 will be updated at its next revision. Until then this memo",
        "applies.", "", "Thank you,  T.O."]
    _fact(d, "memo:waiver", "every certificate that shows a waiver of subrogation or primary and non-contributory "
          "wording must be reviewed by Monica Ruelas before it is sent. If Monica is out, Jared Pickett",
          "Monica Ruelas reviews them (Jared Pickett if she is out), effective October 1, 2026.",
          [["Monica", "Ruelas"]], ["Who has to check a cert with a waiver of subrogation before it goes out?"],
          anchor="waiver")

    d = Doc("procedures", "2026-10-07 staff meeting notes.txt", "Staff meeting notes 2026-10-07", "2026-10-07",
            kind="txt")
    d.text = """staff mtg 10/7/26   (notes - Kayla)
present: Diane, Roy, Teresa, Calvin, Monica, Jared, Lena, Sofia, Grant, Patrice, Evan, Owen, Marisol, Kayla

1. renewals
 - Monica: Stonecrop + Ironbridge renewals coming in w/ bigger increases than last yr
 - DECIDED: commercial renewals now start 60 days before exp (was 45). Teresa to update SOP-03
 - Jared asked about personal lines - no change, stays 30 days

2. holiday schedule
 - office closed Thurs+Fri for Thanksgiving (Nov 26-27)
 - Evan out Nov 23-25 too, claims calls go to Monica those days

3. printer
 - big copier in copy room is leased, service # is on the sticker. dont call the lease co for paper jams, Marisol has the key for the side panel

4. AI assistant pilot
 - Teresa: testing the office knowledge assistant in Nov. it only answers from our documents and shows where the answer came from.
 - Diane: HR + commission stuff stays locked to who can see it now

next mtg: 11/4
"""
    _fact(d, "mtg:renewal60", "commercial renewals now start 60 days before exp (was 45)",
          "60 days before expiration, decided at the October 7, 2026 staff meeting (SOP-03 still says 45).",
          [["60"]], ["How far ahead do we start commercial renewals now?"], anchor="DECIDED: commercial renewals")
    _fact(d, "mtg:evanout", "Evan out Nov 23-25 too, claims calls go to Monica those days",
          "Monica Ruelas takes claims calls November 23-25 while Evan is out.", [["Monica"]],
          ["Who covers claims calls when Evan is out the week of Thanksgiving?"], anchor="Evan out Nov",
          topic="claims")
    _fact(d, "mtg:copier", "dont call the lease co for paper jams, Marisol has the key for the side panel",
          "Don't call the lease company; Marisol Tate has the key to the side panel.", [["Marisol"]],
          ["The copier is jammed, who do I get?"], anchor="Marisol has the key")

    d = Doc("procedures", "2026-06-02 staff meeting notes.txt", "Staff meeting notes 2026-06-02", "2026-06-02",
            kind="txt")
    d.text = """Staff meeting June 2 2026 - notes by Marisol

- Welcome Owen (accounting) - started 5/26
- parking lot repaving June 15-16, park at the church lot across Quarry Bend those 2 days
- Cumberland Wren rep visiting 6/18 for lunch & learn on their new home program. Personal lines team attend.
- Reminder from Teresa: lock screens!! two unlocked PCs found last week
- Roy: Bluewick still not taking any roofers. Sawtooth Roofing declined again. dont bother submitting roofing there.
- next meeting July 7
"""
    _fact(d, "mtg:repave", "parking lot repaving June 15-16, park at the church lot across Quarry Bend",
          "At the church lot across Quarry Bend Road on June 15-16.", [["church"]],
          ["Where did we park during the lot repaving?"], anchor="church lot")

    d = Doc("procedures", "FW FW Cumberland Wren new roof credit.txt",
            "Forwarded email: Cumberland Wren new roof credit", "2026-05-12", kind="txt")
    d.text = """From: Grant Whitley
Sent: Tuesday, May 12, 2026 9:14 AM
To: Personal Lines
Subject: FW: FW: Cumberland Wren - new roof credit

FYI see below, this is the one Holly mentioned. -G

-----Original Message-----
From: Patrice Nolan
Sent: Monday, May 11, 2026 4:52 PM
To: Grant Whitley
Subject: FW: Cumberland Wren - new roof credit

can you send this to the team, I keep getting asked

-----Original Message-----
From: Holly Brennan <hbrennan@cwren.example.com>
Sent: Monday, May 11, 2026 3:30 PM
Subject: Cumberland Wren - new roof credit

Agents,
Starting with policies effective June 1, 2026, homes with a roof replaced in the last 12 months get a
new-roof credit of 7% on the homeowners premium. Send us the contractor's invoice showing the completion
date. Impact-resistant shingles (Class 4) get an additional 5%.

Holly Brennan
Personal Lines Underwriting, Cumberland Wren Mutual
(615) 555-0184
"""
    _fact(d, "fw:roofcredit", "new-roof credit of 7% on the homeowners premium",
          "7% credit for a roof replaced in the last 12 months (plus 5% for Class 4 impact-resistant shingles), "
          "with the contractor's invoice.", [["7%"]],
          ["How much is the Cumberland Wren new roof discount?"], anchor="new-roof credit of 7%")

    d = Doc("procedures", "Phone extensions and who's who.md", "Phone extensions and who's who", "2026-06-01",
            kind="md")
    d.text = """# Phone extensions and who's who

Updated: 2026-06-01

Main line (865) 555-0100. Dial the extension at the greeting.

| Ext | Name | Role |
|---|---|---|
| 200 | Marisol Tate | Front desk |
| 201 | Diane Marlow | Owner |
| 202 | Roy Finch | Partner, commercial |
| 203 | Teresa Okafor | Office manager |
| 210 | Calvin Brandt | Commercial producer |
| 211 | Monica Ruelas | Commercial account manager |
| 212 | Jared Pickett | Commercial account manager |
| 213 | Lena Hutchins | Certificates |
| 220 | Sofia Delgado | Personal lines producer |
| 221 | Grant Whitley | Personal lines account manager |
| 222 | Patrice Nolan | Personal lines account manager |
| 230 | Evan Sorensen | Claims |
| 240 | Owen Brightwater | Accounting |
| 250 | Kayla Ingram | Marketing |

## Who to ask

- Certificates: Lena (ext 213), backup Monica or Jared
- Claims: Evan (ext 230)
- Billing and commissions: Owen (ext 240)
- Anything about the office, HR or IT: Teresa (ext 203)
"""
    _fact(d, "ext:lena", "| 213 | Lena Hutchins | Certificates |", "Extension 213.", [["213"]],
          ["What's Lena's extension?"], anchor="Lena Hutchins")

    d = Doc("procedures", "AMS tips.md", "AMS tips (intranet page)", "2025-12-03", kind="md")
    d.text = """# AMS tips

Updated: 2025-12-03

Collected tips from the team. Edit freely.

## Activity codes we use

- CERT - certificate issued
- CLM - claim reported
- REN - renewal review
- END - policy change / endorsement
- NB - new business submission
- CX - cancellation

## Searching

Search by policy number with the carrier prefix (for example IBC-GL-) to avoid pulling up the wrong client.
Use the "Include inactive" box to find old clients.

## Attachments

Drag and drop works in the attachments tab. Files over 25 MB will not upload; split big PDFs first.
"""
    _fact(d, "ams:cx", "CX - cancellation", "CX.", [["CX"]], ["What's the AMS activity code for a cancellation?"],
          anchor="CX - cancellation")
    _fact(d, "ams:25mb", "Files over 25 MB will not upload", "25 MB; split big PDFs first.", [["25"]],
          ["Why won't my PDF upload to the AMS?"], anchor="Files over 25 MB")

    d = Doc("carriers", "Fax from Stonecrop - apartment roof inspections (scan).png",
            "Fax from Stonecrop: apartment roof inspections", "2026-10-20", kind="scan")
    d.scan_lines = [
        "FAX  10/20/2026  14:02   FROM: STONECROP MUTUAL  P.1/1", "",
        "TO: Marlow & Finch Insurance Agency", "ATTN: Commercial lines", "",
        "RE: Apartment buildings - roof inspections", "",
        "For apartment buildings with 13 or more units, Stonecrop",
        "will now order a roof inspection at every renewal. The",
        "insured must allow access within 30 days of the request.", "",
        "This applies to renewals effective on or after 12/1/2026.", "",
        "Questions: Dana Whitcomb (865) 555-0183"]
    _fact(d, "fax:sc_roof", "apartment buildings with 13 or more units, Stonecrop will now order a roof "
          "inspection at every renewal", "Stonecrop orders a roof inspection at every renewal for apartment "
          "buildings with 13+ units (renewals on or after 12/1/2026).", [["13"]],
          ["Does Stonecrop inspect apartment roofs at renewal?"], anchor="roof inspection", carrier="Stonecrop")
