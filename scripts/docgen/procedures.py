"""Office procedures (SOPs) and short coverage training guides, all invented."""
from .base import Doc, title_block


def F(fid, text, answer, keys, *q, **meta):
    return ("fact", fid, text, answer, keys, list(q), meta)


def _put(d, item, bullet=True):
    if isinstance(item, tuple) and item[0] == "fact":
        _, fid, text, answer, keys, qs, meta = item
        d.fact(fid, text, answer=answer, keys=keys, q=qs, bullet=bullet, **meta)
    else:
        d.blocks.append(("body", ("- " if bullet else "") + item))


def sop(code, title, revised, owner, purpose, who, steps, notes, mistakes, history, kind="pdf", topic=None):
    d = Doc("procedures", f"{code} {title}.{'md' if kind == 'md' else 'pdf'}", f"{code}: {title}", revised,
            kind=kind, owner=owner, header=f"Marlow & Finch Insurance Agency - {code} {title}")
    d.topic = topic
    title_block(d, code, owner)
    d.h2("Purpose")
    _put(d, purpose, bullet=False)
    d.h2("Who does this")
    _put(d, who, bullet=False)
    d.h2("Before you start")
    d.li("Open the client record in the AMS and confirm you have the right client and policy.",
         "If anything in this procedure conflicts with a carrier's instructions, the carrier's instructions win; "
         "tell the procedure owner so this document can be updated.")
    d.pb().h2("Steps")
    for i, s in enumerate(steps, 1):
        if isinstance(s, tuple):
            _, fid, text, answer, keys, qs, meta = s
            d.fact(fid, f"{i}. {text}", answer=answer, keys=keys, q=qs, anchor=text[:60], **meta)
        else:
            d.p(f"{i}. {s}")
    d.pb().h2("Notes and scripts")
    for n in notes:
        _put(d, n)
    d.pb().h2("Common mistakes")
    for m in mistakes:
        _put(d, m)
    d.h2("Revision history")
    for h in history:
        d.small(h)
    return d


def build():
    sop("SOP-01", "Issuing a Certificate of Insurance", "2025-08-12", "Lena Hutchins",
        "Issue accurate certificates of insurance for commercial clients, quickly, without ever showing coverage "
        "the policy does not have.",
        "Lena Hutchins issues certificates. Monica Ruelas and Jared Pickett cover when she is out.",
        [F("cert:intake", "Requests come in to certs@marlowfinch.example.com or by phone. Standard turnaround is "
           "one business day from when the request is received.", "One business day.",
           [["one business day", "1 business day", "next business day"]],
           "How long do we have to turn around a certificate request?", "what's our cert turnaround"),
         F("cert:rush", "Same-day (rush) requests received before 2:00 p.m. go out the same day. Rush requests "
           "received after 2:00 p.m. go out by 10:00 a.m. the next business day.",
           "Before 2 p.m. same day; after 2 p.m. by 10 a.m. next business day.", [["2:00", "2 p.m.", "2pm", "2 pm"]],
           "A client called at 3:30 and needs a cert today for a job tomorrow. When will it go out?",
           "what's the cutoff for same day certs"),
         "Find the policy in the AMS and check that it is in force on the date the certificate is needed.",
         F("cert:holder", "Type the certificate holder's name and address exactly as it appears on the contract "
           "or written request. Do not abbreviate.", "Exactly as on the contract; no abbreviations.",
           [["exactly", "as it appears", "contract"]], "How should the certificate holder name be entered?"),
         F("cert:ai", "Only show a certificate holder as additional insured if the policy has an additional "
           "insured endorsement that covers them. Check the Endorsements tab in the AMS before checking the box.",
           "Only if the policy has an additional insured endorsement covering them; check the Endorsements tab.",
           [["endorsement"]], "Can I just check the additional insured box on a cert if the client asks?",
           "client wants the GC listed as additional insured - ok to just add it?"),
         "Attach any endorsement pages the holder asked for, as a PDF behind the certificate.",
         F("cert:log", "Log every certificate in the AMS as an activity with the code CERT, including who asked "
           "and where it was sent.", "Activity code CERT.", [["CERT"]],
           "What activity code do we use for certificates in the AMS?"),
         "Email the certificate from certs@ and copy the client unless the client asked not to be copied.",
         "If the request asks for wording that changes coverage (for example hold-harmless language), do not "
         "issue it. Send it to the account manager."],
        ["Certificates are for information only. They do not change the policy.",
         F("cert:personal", "We do not issue certificates on personal lines policies. For a landlord or lender "
           "who asks, send the evidence of insurance from the carrier's portal.",
           "We don't; send the evidence of insurance from the carrier portal.", [["portal", "evidence"]],
           "A renter's landlord wants a certificate on a Cumberland Wren renters policy. What do I do?"),
         "Script: \"I can get that certificate out to you within one business day. Can you email the contract "
         "page that lists the insurance requirements to certs@?\""],
        ["Showing a holder as additional insured when no endorsement exists.",
         "Typing a holder name from memory instead of from the request.",
         "Forgetting to log the CERT activity, which leaves no record if the holder later says they never got it."],
        ["2025-08-12  Rush cutoff moved from 3:00 p.m. to 2:00 p.m. (T. Okafor)",
         "2023-02-01  First version (L. Hutchins)"])

    sop("SOP-02", "Taking a Claim Call", "2025-11-03", "Evan Sorensen",
        "Make sure every client who reports a loss gets the right carrier claim number, is logged, and hears back "
        "from our claims advocate.",
        "Anyone who answers the phone. Evan Sorensen follows up on every claim.",
        ["Stay calm and ask if anyone is hurt. If someone is injured and emergency services have not been called, "
         "tell them to call 911 first.",
         F("claim:collect", "Collect: date and time of loss, location, what happened, injuries, police or fire "
           "report number, and whether photos were taken.",
           "Date/time, location, what happened, injuries, police/fire report number, photos.",
           [["report number", "police"]], "What info do I need to get when someone calls in a claim?", topic="claims"),
         F("claim:line", "Give the client the carrier's 24-hour claim line from the carrier list and suggest they "
           "call while you are logging the call.", "Give the carrier's 24-hour claim line.", [["claim line"]],
           topic="claims"),
         F("claim:log", "Log the call in the AMS as an activity with the code CLM and forward the notes to "
           "claims@marlowfinch.example.com.", "Activity code CLM and email claims@.", [["CLM"]],
           "What activity code is used for a claim call?", topic="claims"),
         F("claim:callback", "Tell the client that Evan Sorensen, our claims advocate, will call them back within "
           "one business day.", "Evan Sorensen calls back within one business day.",
           [["one business day", "1 business day"]], "When does the client get a call back after reporting a claim?",
           topic="claims"),
         F("claim:never", "Never tell a caller that a loss is or is not covered. Say: \"The adjuster decides "
           "coverage. My job is to get your claim reported and make sure someone follows up.\"",
           "Never say whether a loss is covered; the adjuster decides.", [["adjuster"]],
           "A client asks if their claim will be covered. What should I say?", topic="claims"),
         F("claim:spanish", "Spanish-speaking callers: transfer to Sofia Delgado. If she is out, take the "
           "carrier and policy number and use the carrier's interpreter line.",
           "Transfer to Sofia Delgado; if she's out use the carrier's interpreter line.", [["Sofia", "Delgado"]],
           "A caller reporting a claim only speaks Spanish. Who do I transfer to?", topic="claims"),
         "For auto claims, also collect the other driver's name, insurance company and policy number if known."],
        [F("claim:afterhours", "After hours, the office phone message at (865) 555-0111 tells callers to phone "
           "their carrier's claim line directly. Evan reviews after-hours claims first thing the next business "
           "morning.", "Callers are told to phone the carrier's claim line; Evan reviews them next morning.",
           [["carrier"]], topic="claims"),
         "Water losses: tell the client to stop the water source and take photos before cleanup starts. Keep "
         "receipts for any emergency repairs."],
        ["Promising coverage on the phone.", "Not giving the claim line, so the client has to call back.",
         F("claim:largeloss", "Forgetting to tell Diane Marlow the same day about any claim with a serious injury "
           "or an estimated loss over $100,000.", "Tell Diane Marlow the same day.", [["Diane", "Marlow"]],
           "Who needs to know about a really big claim, like over $100k?", topic="claims")],
        ["2025-11-03  Added large-loss rule (E. Sorensen)", "2024-01-08  First version"], topic="claims")

    sop("SOP-03", "Commercial Renewal Workflow", "2025-05-19", "Monica Ruelas",
        "Renew commercial policies on time, with a review of exposures and a chance to remarket when price or "
        "coverage changes.",
        "Commercial account managers (Monica Ruelas, Jared Pickett). Producers join reviews for larger accounts.",
        [F("ren:start", "Start the renewal 45 days before the expiration date: open the renewal task in the AMS "
           "and request updated exposures from the client.", "45 days before expiration.",
           [["45 days", "60 days"]], "How far ahead do we start commercial renewals?",
           "when do I kick off a commercial renewal"),
         "Order loss runs from the current carrier if the account will be remarketed.",
         F("ren:remarket", "If the renewal premium goes up more than 15%, remarket the account to at least two "
           "other carriers.", "Remarket to at least two other carriers if premium rises more than 15%.",
           [["15%"]], "When do we have to remarket a commercial renewal?",
           "renewal went up 18 percent, do I need to shop it"),
         F("ren:meeting", "Accounts with annual premium over $25,000 get a renewal review meeting with the "
           "producer and the client.", "Over $25,000 annual premium.", [["$25,000", "25,000", "25k"]],
           "Which commercial accounts get a renewal review meeting?"),
         "Offer an umbrella to every commercial account without one, and record the answer (see SOP-21).",
         "Send the renewal summary letter at least 30 days before expiration.",
         "Once the client approves, bind the renewal, request the invoice, and update the AMS."],
        ["The renewal checklist in the AMS has a line for each step. Do not close the task until every line is "
         "checked.", "Script for increases: \"Your carrier's renewal came in higher this year. Before you decide, "
         "I'd like to shop it with two other companies we work with.\""],
        ["Starting too late to remarket.", "Not recording that an umbrella was offered."],
        ["2025-05-19  Added umbrella offer step (M. Ruelas)", "2022-09-12  First version"])

    sop("SOP-04", "Personal Lines Renewal Review", "2025-09-02", "Grant Whitley",
        "Review personal lines renewals so clients are not surprised by price or coverage changes.",
        "Personal lines account managers (Grant Whitley, Patrice Nolan).",
        [F("plren:start", "Review each personal lines renewal 30 days before it renews.", "30 days before.",
           [["30 days", "thirty days"]], "How early do we review personal lines renewals?"),
         F("plren:call", "If the premium goes up more than 10%, call the client. If it goes up more than 20%, "
           "also requote with at least one other carrier.",
           "Call the client over 10%; requote with another carrier over 20%.", [["10%"], ["20%"]],
           "A homeowners renewal went up 12%. What do I need to do?"),
         "Check that drivers, vehicles and the mailing address are still correct.",
         "Note any roof, alarm or new-purchase discounts the client may now qualify for.",
         "Log the review as activity code REN in the AMS."],
        ["Clients who pay by bank draft do not get a paper bill; remind them of the new amount by phone or email."],
        ["Missing a teen driver who now has a license."],
        ["2025-09-02  Changed review window from 21 to 30 days"])

    sop("SOP-05", "Cancelling a Policy at the Client's Request", "2025-04-14", "Patrice Nolan",
        "Cancel policies correctly when a client asks, with the paperwork the carriers require.",
        "Account managers for the line of business.",
        [F("cx:signed", "Get a signed cancellation request from the named insured. An e-signature through the "
           "agency's e-sign tool is acceptable; a verbal request is not.",
           "A signed request from the named insured; e-signature OK, verbal not accepted.",
           [["signed", "signature"]], "Can a client cancel their policy over the phone?",
           "client called and wants to cancel - can I just do it"),
         F("cx:backdate", "The cancellation date cannot be earlier than the day we receive the signed request, "
           "unless the client shows proof that replacement coverage started earlier.",
           "Not earlier than the day we receive the signed request, unless proof of earlier replacement coverage.",
           [["proof", "replacement"]], "Can we backdate a cancellation?"),
         "Notify any mortgage company or lienholder listed on the policy.",
         "Submit the cancellation to the carrier through its portal and save the confirmation to the client file.",
         "Tell the client that any return premium comes from the carrier and usually takes 2 to 4 weeks."],
        ["Before cancelling a home or auto policy, ask whether new coverage is already in place. A gap in "
         "coverage can raise their future premiums."],
        ["Cancelling the wrong policy when the client has more than one with the same carrier."],
        ["2025-04-14  Added e-signature (P. Nolan)"])

    sop("SOP-06", "Nonpayment Notices", "2025-04-14", "Owen Brightwater",
        "Help clients avoid a cancellation for nonpayment when a carrier sends a notice.",
        "Accounting (Owen Brightwater) with the account manager.",
        [F("np:call", "When a carrier nonpayment notice arrives, call the client within 2 business days and log "
           "the call.", "Within 2 business days.", [["2 business days", "two business days"]],
           "How fast do we have to call a client about a nonpayment notice?"),
         "If the client says they paid, ask for the confirmation number and check the carrier's billing portal.",
         "If the policy cancels, tell the client in writing and note the reinstatement rules for that carrier."],
        ["We never pay a client's premium for them or lend money for premium."],
        ["Waiting for the client to call us."], ["2025-04-14  First version"])

    sop("SOP-07", "Policy Changes and Endorsements", "2024-10-01", "Jared Pickett",
        "Make policy changes accurately and on the date the client needs them.",
        "Account managers for the line of business.",
        ["Get the change in writing (email is fine) from the client or an authorized contact on file.",
         F("end:vehicle", "Requests to add a vehicle are processed the same business day they are received.",
           "Same business day.", [["same business day", "same day"]], "How quickly do we add a vehicle?"),
         "Ask for the effective date. Changes cannot be backdated without carrier approval.",
         "Submit the change through the carrier portal or by email to the carrier, and save the confirmation.",
         "Send the client the revised ID cards or declarations when the carrier issues them."],
        ["Adding an additional insured to a commercial policy may need underwriter approval; allow 2-3 business "
         "days."],
        ["Telling a client a change is done before the carrier confirms it."], ["2024-10-01  First version"])

    sop("SOP-08", "New Commercial Business Submission", "2025-02-20", "Calvin Brandt",
        "Prepare complete submissions so carriers quote quickly.",
        "Commercial producers with an account manager.",
        [F("nb:clearance", "Check the AMS for any earlier submission for the same business in the past 12 months "
           "before contacting carriers, so we don't clash with another agency's submission.",
           "Check the AMS for submissions in the past 12 months.", [["12 months", "twelve months"]],
           "What do I check before submitting a new commercial account to carriers?"),
         "Pick markets using each carrier's underwriting guide. Ironbridge is our first choice for most small "
         "commercial accounts; Stonecrop for simple BOP risks; Bluewick for contractors and hard-to-place risks.",
         F("nb:quotes", "Aim for at least 3 quotes on any account over $10,000 in expected premium.",
           "At least 3 quotes for accounts over $10,000 premium.", [["3 quotes", "three quotes"]],
           "How many quotes should we get on a new commercial account?"),
         "Build the submission: application, loss runs, supplemental questionnaires and photos.",
         "Present quotes in the proposal template, with a coverage comparison."],
        ["Record every carrier that declined and why. It helps with the next submission."],
        ["Sending an incomplete submission; carriers put them at the bottom of the pile."],
        ["2025-02-20  Added market selection guidance"])

    sop("SOP-09", "Personal Auto Quote", "2025-06-30", "Sofia Delgado",
        "Quote personal auto accurately the first time.", "Personal lines producers and account managers.",
        ["Gather every driver's name, date of birth and license number, and every vehicle's VIN.",
         "Ask for the current declarations page to see current limits and prior insurance.",
         F("pa:limits", "Quote at least 100/300/100 liability limits unless the client asks for less in writing.",
           "At least 100/300/100.", [["100/300/100", "100/300"]], "What liability limits do we quote by default on auto?"),
         "Quote Cumberland Wren first. If it declines, note the reason in the AMS.",
         "Explain any driver exclusion in writing."],
        ["The carrier orders motor vehicle reports. Do not run them ourselves."],
        ["Leaving off a household driver."], ["2025-06-30  Raised default limits to 100/300/100"])

    sop("SOP-10", "Homeowners Quote", "2025-06-30", "Sofia Delgado",
        "Quote homes with the right replacement cost and the information underwriters need.",
        "Personal lines producers and account managers.",
        ["Run the replacement cost estimator in the carrier portal; do not just use the purchase price.",
         "Ask for roof age and type, heating type, and updates to wiring and plumbing.",
         F("ho:photos", "For homes over 30 years old, ask the client for photos of the roof and the electrical "
           "panel before quoting.", "Roof and electrical panel photos for homes over 30 years old.",
           [["30 years"]], "When do we need photos for a homeowners quote?"),
         "Offer a personal umbrella if the client has a pool, a teen driver or rental property."],
        ["Mortgage company details go in the AMS so the carrier bills correctly."],
        ["Quoting the purchase price instead of the replacement cost."], ["2025-06-30  First version"])

    sop("SOP-11", "Mail and Fax Intake", "2024-03-11", "Marisol Tate",
        "Get every piece of paper mail and fax into the AMS the day it arrives.", "Front desk.",
        [F("mail:sameday", "Open and scan all mail and faxes the same business day they arrive.",
           "The same business day.", [["same business day", "same day"]], "How fast does incoming mail get scanned?"),
         "Name each scan using SOP-12.",
         "Route by type: certificates to certs@, claims to claims@, carrier notices to the account manager, checks "
         "to accounting.", "Put checks in the locked drop box for accounting; never leave them on a desk."],
        ["Faxes arrive on (865) 555-0199 and print in the copy room."],
        ["Scanning a check but not handing the original to accounting."], ["2024-03-11  First version"])

    sop("SOP-12", "Scanning and Naming Documents", "2024-03-11", "Teresa Okafor",
        "Make documents easy to find later.", "Everyone who saves a document to the AMS.",
        [F("scan:name", "Name files as YYYY-MM-DD Client name - document type, for example \"2026-03-02 Cedar "
           "Bend Apartments - loss runs\".", "YYYY-MM-DD Client name - document type.", [["YYYY-MM-DD"]],
           "How should I name a scanned document?"),
         "Scan in black and white at 300 dpi unless the document has photos.",
         "Save to the client's attachments in the AMS, not to the desktop."],
        ["Shred the paper after scanning unless it is a signed original we must keep (see SOP-24)."],
        ["Saving files to the desktop."], ["2024-03-11  First version"])

    sop("SOP-13", "Answering the Phone", "2024-06-03", "Marisol Tate",
        "Give every caller a friendly, consistent start.", "Front desk, and anyone covering the phones.",
        [F("phone:rings", "Answer within 3 rings: \"Thank you for calling Marlow & Finch, this is (name). How can "
           "I help you?\"", "Within 3 rings.", [["3 rings", "three rings"]], "How fast should we answer the phone?"),
         "Ask for the client's name and policy type, then transfer to the right team.",
         F("phone:vm", "Return voicemails within 4 business hours.", "Within 4 business hours.",
           [["4 business hours", "four business hours"]], "What's our callback time for voicemails?"),
         "If the person they want is out, offer the team's voicemail or another team member."],
        ["Extensions are listed on the intranet page \"Phone extensions and who's who\"."],
        ["Putting a caller on hold for more than a minute without checking back."], ["2024-06-03  First version"])

    sop("SOP-14", "Handling a Client Complaint", "2025-01-15", "Teresa Okafor",
        "Resolve complaints quickly and keep a record.", "Anyone who receives a complaint.",
        [F("comp:ack", "Acknowledge the complaint within 1 business day and log it in the complaint log.",
           "Within 1 business day.", [["1 business day", "one business day"]],
           "How quickly do we acknowledge a complaint?"),
         F("comp:resolve", "Aim to resolve it within 10 business days. Anything not resolved by then goes to "
           "Diane Marlow.", "10 business days; then escalate to Diane Marlow.",
           [["10 business days", "ten business days"]], "Who handles a complaint that's dragging on?"),
         "If the complaint is about a carrier, help the client contact the carrier and note it in the log."],
        ["Written complaints are kept for 5 years."], ["Arguing with the client."], ["2025-01-15  First version"])

    sop("SOP-15", "Premium Payments Received at the Office", "2025-07-07", "Owen Brightwater",
        "Handle client payments safely and deposit them on time.", "Accounting, front desk.",
        [F("pay:cash", "We accept cash only up to $200, with a printed receipt. Larger amounts must be paid by "
           "check, card through the carrier portal, or bank draft.", "Up to $200 with a receipt.",
           [["$200", "200"]], "Can a client pay us in cash?", "client wants to pay 450 cash at the front desk"),
         F("pay:deposit", "Record every check in the deposit log and deposit it into the premium trust account "
           "within 2 business days.", "Within 2 business days, into the premium trust account.",
           [["2 business days", "two business days"]], "How quickly do checks have to be deposited?"),
         "Card payments are taken only through the carrier's portal. We never write down card numbers.",
         "Give the client a receipt for every payment."],
        ["Questions about the trust account go to Owen Brightwater."],
        ["Leaving checks in an unlocked drawer overnight."], ["2025-07-07  Lowered cash limit to $200"])

    sop("SOP-16", "Return Premium and Refunds", "2024-11-18", "Owen Brightwater",
        "Make sure clients get money owed to them.", "Accounting.",
        ["Return premiums come from the carrier. On agency-billed policies, the carrier pays the agency and we "
         "issue a check.",
         F("ref:issue", "On agency-billed policies, issue the refund check within 10 business days of receiving "
           "the carrier's return premium.", "Within 10 business days.", [["10 business days", "ten business days"]],
           "How long do we have to send a refund on an agency-billed policy?"),
         "Log the refund in the AMS and attach a copy of the check."],
        [], ["Holding refunds until month end."], ["2024-11-18  First version"])

    sop("SOP-17", "Workers Compensation Premium Audits", "2025-03-03", "Jared Pickett",
        "Help clients through the year-end payroll audit without surprises.", "Commercial account managers.",
        [F("audit:remind", "Remind workers comp clients 60 days before the policy expires to keep payroll "
           "records and certificates from their subcontractors ready for the audit.",
           "60 days before expiration.", [["60 days", "sixty days"]],
           "When do we remind clients about the workers comp audit?"),
         "Review the audit result when it arrives. If it looks wrong, ask the carrier for the worksheet.",
         "Subcontractors without their own workers comp certificate may be charged as employees."],
        ["Harrow Vale pay-as-you-go clients usually have smaller audit adjustments."],
        ["Not asking for subcontractor certificates during the year."], ["2025-03-03  First version"])

    sop("SOP-18", "Requesting Loss Runs", "2024-08-05", "Lena Hutchins",
        "Get loss history from carriers for remarketing and new business.", "Certificates and commercial service.",
        ["Request loss runs through the carrier portal when possible.",
         F("lr:followup", "If the loss runs are not received in 5 business days, follow up with the carrier.",
           "Follow up after 5 business days.", [["5 business days", "five business days"]],
           "When do I follow up on loss runs we asked for?"),
         "Save them to the client file using SOP-12 naming."], [], ["Requesting the wrong policy years."],
        ["2024-08-05  First version"])

    sop("SOP-19", "Adding a Driver to a Personal Auto Policy", "2025-06-30", "Grant Whitley",
        "Add drivers correctly and explain the price change.", "Personal lines account managers.",
        ["Get the driver's name, date of birth, license number and date first licensed.",
         F("drv:teen", "When a household teen gets a learner's permit, add them to the policy at no charge until "
           "they are fully licensed; tell the client to call us the day the license is issued.",
           "Add them at no charge while on a permit; call us when licensed.", [["permit"]],
           "Does a kid with a learner's permit need to be added to the policy?"),
         "Ask about good student and teen driver monitoring discounts."], [],
        ["Waiting until renewal to add a newly licensed driver."], ["2025-06-30  First version"])

    sop("SOP-20", "Serving Spanish-Speaking Clients", "2024-05-20", "Sofia Delgado",
        "Serve Spanish-speaking clients as well as anyone else.", "Everyone.",
        ["Sofia Delgado is our bilingual producer. Transfer Spanish-speaking callers to her when she is in.",
         F("es:docs", "Cumberland Wren provides Spanish-language policy documents on request; Ironbridge does "
           "not.", "Cumberland Wren does; Ironbridge does not.", [["Cumberland Wren"]],
           "Which carrier can give a client policy documents in Spanish?"),
         "Never use a family member under 18 as an interpreter for policy discussions."], [], [],
        ["2024-05-20  First version"])

    sop("SOP-21", "E&O Prevention Checklist", "2025-05-19", "Diane Marlow",
        "Reduce the chance of an errors-and-omissions claim against the agency.", "Every licensed staff member.",
        [F("eo:umbrella", "Offer an umbrella to every client who doesn't have one at least once a year, and record "
           "the answer in the AMS. If the client declines, get a signed or emailed declination.",
           "Offer it yearly and record the answer; get a signed or emailed declination.", [["declin"]],
           "What do we do if a client turns down an umbrella?"),
         "Never promise coverage, bind coverage or quote a price by email. A licensed person sends any quote.",
         "Write down what you told the client on every coverage conversation.",
         "Read back changes to the client before submitting them."], [], [], ["2025-05-19  First version"])

    sop("SOP-22", "Customer Data and Privacy", "2025-10-06", "Teresa Okafor",
        "Protect client information.", "Everyone.",
        [F("priv:leave", "No customer data leaves the office (by email, USB drive, cloud service or paper) "
           "without the office manager's OK.", "Not without the office manager's OK.",
           [["office manager", "Teresa", "Okafor"]], "Can I email a client list to a vendor?",
           "can I take client files home on a usb"),
         F("priv:ssn", "Never email Social Security numbers or bank account numbers. Use the secure upload "
           "portal.", "Use the secure upload portal, never email.", [["portal"]],
           "How should a client send us their Social Security number?"),
         F("priv:lost", "Report a lost phone, laptop or badge to Teresa Okafor within 1 hour.",
           "Report to Teresa Okafor within 1 hour.", [["1 hour", "one hour"]],
           "What do I do if I lose my work laptop?"),
         "Lock your screen whenever you leave your desk."], [], [], ["2025-10-06  Added lost device rule"])

    sop("SOP-23", "Opening and Closing the Office", "2024-02-12", "Marisol Tate",
        "Open and close the office the same way every day.", "Front desk; the last person out closes.",
        [F("open:time", "Unlock the front door and turn on the phones by 7:55 a.m.", "7:55 a.m.",
           [["7:55"]], "What time do the phones get turned on in the morning?"),
         "Check the fax tray and the overnight voicemail.",
         "At closing, switch the phones to the after-hours message at 5:00 p.m., lock the drop box and set the "
         "alarm."], [], ["Forgetting to switch the phones to the after-hours message."], ["2024-02-12  First version"])

    sop("SOP-24", "Records Retention", "2024-09-09", "Teresa Okafor",
        "Keep records as long as we need them, and no longer.", "Everyone.",
        [F("ret:client", "Keep client files for 7 years after the last policy with us ends.",
           "7 years after the last policy ends.", [["7 years", "seven years"]],
           "How long do we keep a client's file after they leave?"),
         "Paper that has been scanned is shredded in the locked shred bins, which are emptied every two weeks.",
         "Signed originals (applications, cancellation requests) are scanned and kept for the same period."],
        [], [], ["2024-09-09  First version"])

    sop("SOP-25", "Reviewing Certificates We Receive", "2025-08-12", "Lena Hutchins",
        "Check certificates that clients receive from their vendors and subcontractors.",
        "Certificates and commercial service.",
        [F("inc:min", "The default minimum we check for is $1,000,000 each occurrence / $2,000,000 aggregate "
           "general liability and $1,000,000 auto liability, with the client named as additional insured.",
           "$1M/$2M GL, $1M auto, client as additional insured.", [["$1,000,000", "$1M", "1 million"]],
           "What minimum limits do we look for on a subcontractor's certificate?"),
         F("inc:expiry", "Flag any certificate that expires within 30 days and tell the client.", "30 days.",
           [["30 days", "thirty days"]], "When do we warn a client that a vendor's certificate is expiring?"),
         "If a client's contract sets different minimums, the contract wins."], [], [], ["2025-08-12  First version"])

    training()


GUIDES = [
    ("General liability", [
        "General liability covers the business when someone outside it is hurt or their property is damaged "
        "because of the business's operations, premises or products.",
        "Most small commercial policies are written on an occurrence basis: the policy in force when the injury "
        "or damage happens responds, even if the claim comes years later.",
        "The aggregate limit is the most the policy pays in a policy year; each-occurrence is the most for one "
        "event.",
        "Products-completed operations covers injury from work the business has finished, which matters for "
        "contractors.",
        "Common exclusions: injury to the business's own employees (that is workers compensation), damage to "
        "the business's own work, and professional mistakes."]),
    ("Commercial property and the BOP", [
        "Commercial property covers buildings, equipment, inventory and furniture against causes of loss such as "
        "fire, wind and theft.",
        "A businessowners policy (BOP) packages property and general liability for small, simple businesses, "
        "usually at a lower price than buying them separately.",
        "Business income coverage pays lost profit and ongoing expenses while the business is closed after a "
        "covered loss.",
        "Replacement cost pays to replace with new; actual cash value subtracts depreciation.",
        "Coinsurance clauses penalize underinsurance, which is why we use valuation tools."]),
    ("Commercial auto", [
        "Commercial auto covers vehicles owned by the business and the liability from driving them.",
        "Hired and non-owned auto covers the business when employees drive their own cars or rented cars for "
        "work.",
        "Personal auto policies usually exclude vehicles used mainly for business, so contractors with work "
        "trucks need commercial auto.",
        "Driver quality drives price: carriers check motor vehicle reports for every listed driver."]),
    ("Workers compensation", [
        "Workers compensation pays medical bills and lost wages for employees hurt on the job, and protects the "
        "employer from most lawsuits by employees.",
        "Premium is based on payroll by job classification, adjusted at a year-end audit.",
        "Employers liability (part two of the policy) covers lawsuits that fall outside the workers compensation "
        "system.",
        "Uninsured subcontractors can be counted as employees at audit."]),
    ("Umbrella and excess liability", [
        "An umbrella adds liability limits on top of the general liability, auto and employers liability "
        "policies underneath it.",
        "Carriers require minimum underlying limits; if the underlying policy has lower limits, the client pays "
        "the gap.",
        "For personal clients, an umbrella sits over home and auto. Teen drivers, pools and rental properties "
        "are common reasons to recommend one."]),
    ("Homeowners", [
        "A homeowners policy covers the dwelling, other structures, personal property, loss of use and personal "
        "liability.",
        "Dwelling coverage should equal the cost to rebuild, not the market value or purchase price.",
        "Water damage from a sudden burst pipe is usually covered; long-term leaks and flooding from outside "
        "usually are not.",
        "Valuable items such as jewelry often have low limits unless scheduled."]),
    ("Personal auto", [
        "Liability limits are shown as three numbers, for example 100/300/100: bodily injury per person, bodily "
        "injury per accident, and property damage, in thousands of dollars.",
        "Comprehensive covers theft, hail and hitting an animal; collision covers hitting another car or object.",
        "Uninsured motorist coverage protects the client when the at-fault driver has no insurance."]),
    ("Professional liability and cyber", [
        "Professional liability (errors and omissions) covers mistakes in professional services, such as a law "
        "firm missing a filing deadline.",
        "It is usually written on a claims-made basis: the policy in force when the claim is made responds, so "
        "continuous coverage matters.",
        "Cyber insurance covers costs after a data breach or ransomware attack: forensics, notification, and "
        "business interruption.",
        "We place these mostly with Laurel Summit Assurance for law and accounting clients."]),
]


def training():
    for i, (topic, paras) in enumerate(GUIDES, 1):
        d = Doc("procedures", f"Training {i:02d} - Coverage basics - {topic}.pdf",
                f"Training guide: Coverage basics - {topic}", "2024-09-30",
                header=f"Marlow & Finch - Training guide - {topic}")
        title_block(d, f"TRN-{i:02d}", "Sofia Delgado and Roy Finch")
        d.p("This guide is for new staff studying for the property and casualty license and for anyone who "
            "wants a refresher. It explains ideas in plain language; the policy wording always controls.")
        for j, para in enumerate(paras):
            if j % 2 == 0:
                d.pb().h2(f"Part {j // 2 + 1}")
            d.p(para)
            d.p("Example: think about a client like Pine Hollow Landscaping or Cedar Bend Apartments and how this "
                "applies to them. When explaining it to a client, use their own business as the example.")
        d.pb().h2("Check your understanding")
        d.li("Explain this coverage to a coworker in two sentences.", "Name one client who needs it and why.",
             "Find where the limit for this coverage appears on a declarations page.")
