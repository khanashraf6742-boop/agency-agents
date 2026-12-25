#!/usr/bin/env python3
"""Editorial content for the v10 build: statutory chapters, rule cards, back matter.

Everything here is data, not layout. Rule cards are the author's own cues from
the v9 corpus, cleaned, completed where the v9 text was cut, and re-anchored to
the statutory chapter of G.S.R. 868(E).
"""

from __future__ import annotations

from datetime import date

BUILD = {
    "edition": "v10",
    "as_on": date(2026, 12, 25),
    "language": "en-IN",
    "faculty": "CCS (Pension) Rules, 2021",
    "parent_law": "G.S.R. 868(E), Gazette of India (Extraordinary), 20 December 2021",
    "da_rate": 0.63,
    "da_label": "63% w.e.f. 01.07.2026",
    "da_authority": "DoE O.M. No. 1/2(i)/2026-E.II(B) dated 29.10.2026",
    "gratuity_ceiling": 2_500_000,
    "gratuity_ceiling_label": "Rs. 25,00,000 w.e.f. 01.01.2024",
    "gratuity_ceiling_authority": "DoPPW O.M. No. 28/03/2024-P&PW(B)/Gratuity/9559 dated 30.05.2024",
    "pension_floor": 9_000,
    "pension_ceiling": 125_000,
}

# (numeral, name, first rule, last rule)
CHAPTERS = [
    ("I", "Preliminary", 1, 4),
    ("II", "General conditions", 5, 10),
    ("III", "Qualifying service", 11, 30),
    ("IV", "Emoluments and average emoluments", 31, 32),
    ("V", "Classes of pension", 33, 41),
    ("VI", "Premature and voluntary retirement", 42, 43),
    ("VII", "Amount of pension, gratuity, nominations", 44, 49),
    ("VIII", "Family pension, missing employees and pensioners", 50, 51),
    ("IX", "Dearness relief", 52, 52),
    ("X", "Processing and authorisation of pension and gratuity", 53, 70),
    ("XI", "Family pension and gratuity on death in service", 71, 78),
    ("XII", "Family pension and residuary gratuity on death of a pensioner", 79, 80),
    ("XIII", "Payment of pension", 81, 84),
    ("XIV", "Interpretation, relaxation, repeal and saving", 85, 87),
]

# rule -> (short title, card summary). Summaries end with a full stop and are
# self-contained: they never depend on a preceding item.
RULES: dict[int, tuple[str, str]] = {
    1: ("Short title and commencement",
        "These rules are the Central Civil Services (Pension) Rules, 2021 and came into force on the date of "
        "publication in the Official Gazette, i.e. 20 December 2021 (G.S.R. 868(E))."),
    2: ("Application and cut-off date",
        "Applies to Government servants appointed on or before 31.12.2003 and substantively appointed to "
        "pensionable civil posts, including civilian Government servants in the Defence Services, plus the four "
        "categories in the Explanation (induction trainees, earlier non-CCS pension schemes, later appointees "
        "covered by general or special order, and temporary-status casual labourers under Rule 15). It does not "
        "apply to: (a) railway servants; (b) casual and daily-rated employment; (c) persons paid from "
        "contingencies; (d) persons entitled to a Contributory Provident Fund; (e) members of the All India "
        "Services; (f) persons locally recruited for service in Indian establishments abroad; (g) persons on "
        "contract, unless the contract provides otherwise; (h) persons whose conditions of service are regulated "
        "by the Constitution or another law."),
    3: ("Definitions",
        "Defines 26 terms from clause (a) 'Accounts Officer' to clause (z) 'Treasury', including 'Bhavishya', "
        "'e-Pension Payment Order', 'Pension' (includes gratuity except where used in contradistinction to "
        "gratuity, and excludes dearness relief) and 'Pension Disbursing Authority' (RBI-selected banks, Post "
        "Office, Treasury and Accounts Officer); rule 3(2) sends undefined expressions to the Fundamental Rules, "
        "1922."),
    4: ("Transfer from services or posts to which the rules do not apply",
        "A Government servant permanently transferred to a post to which these rules apply becomes subject to "
        "them from the date of transfer, unless within six months of the transfer he opts in writing to remain "
        "covered by the rules of the service he left."),
    5: ("Claims to pension or family pension; last working day",
        "A claim to pension or family pension is governed by the rules in force on the date the Government "
        "servant retires, is retired, is discharged, is allowed to resign, or dies; the day of retirement or "
        "death is treated as a complete working day for qualifying service."),
    6: ("Limitation on number of pensions",
        "A Government servant cannot earn two pensions in the same service or post at the same time or by the "
        "same continuous service, and a re-employed pensioner does not earn a second civil pension except as "
        "Rule 19 allows."),
    7: ("Pension and family pension subject to future good conduct",
        "Future good conduct is an implied condition of every grant of pension and family pension; the "
        "Appointing Authority may withhold or withdraw pension, in whole or in part, on conviction of a serious "
        "crime or on a finding of grave misconduct, subject to the minimum pension under Rule 44 and to the "
        "opportunity of being heard."),
    8: ("Power to withhold or withdraw pension",
        "Pension or gratuity may be withheld or withdrawn, and pecuniary loss recovered, where departmental or "
        "judicial proceedings find grave misconduct or negligence during service. As substituted by G.S.R. "
        "770(E) dated 07.10.2022 the competent authority is the President (where the President is the appointing "
        "authority), the Secretary of the administrative Ministry or Department, or the C&AG for the Indian "
        "Audit and Accounts Department; UPSC is consulted and an appeal lies to the President under Rule 8(6A) "
        "against orders of any other authority."),
    9: ("Commercial employment after retirement",
        "A retired Group 'A' officer must obtain prior sanction of the Government, by applying in Form 1, before "
        "accepting commercial employment within one year of retirement; breach may lead to withdrawal of "
        "pension."),
    10: ("Employment under a foreign Government or international body",
         "A retired Group 'A' officer requires prior permission of the Central Government before accepting "
         "employment under a foreign Government or an international organisation."),
    11: ("Commencement of qualifying service",
         "Qualifying service begins on the date the Government servant takes charge of the first post to which "
         "he is appointed, substantively or in an officiating or temporary capacity, provided the officiating or "
         "temporary service is followed without interruption by substantive appointment."),
    12: ("Conditions subject to which service qualifies",
         "Service qualifies only if the duties and pay are regulated by the Government or under conditions "
         "determined by it, and the pay is paid from the Consolidated Fund of India or of a State or a Local "
         "Fund administered by the Government."),
    13: ("Service in a State Government",
         "Continuous pensionable service in a State Government rendered before permanent transfer to the Centre "
         "or before technical resignation counts as qualifying service, subject to the conditions in the rule."),
    14: ("Service in an autonomous body",
         "Service in a Central or State autonomous body with a non-contributory pension scheme similar to the "
         "CCS (Pension) Rules, 1972 counts as qualifying service on transfer to a Central Government post, "
         "subject to the conditions in the rule."),
    15: ("Temporary-status service",
         "Fifty per cent of the service rendered in a temporary-status capacity conferred on or before "
         "31.12.2003 under the 1993 Casual Labourers Scheme counts as qualifying service where the temporary "
         "status was followed without interruption by regular appointment."),
    16: ("Service on probation",
         "Service rendered on probation against a post qualifies if it is followed by confirmation in the same "
         "or another post."),
    17: ("Apprenticeship",
         "Apprenticeship does not qualify, except for Subordinate Accounts Service apprentices in the Indian "
         "Audit and Accounts Department; apprenticeship followed by appointment under the Apprentices Act does "
         "not count."),
    18: ("Contract service followed by regular appointment",
         "Initial service on contract followed without interruption by regular appointment counts as qualifying "
         "service if the emoluments of the contract post were paid from a source specified in Rule 12."),
    19: ("Re-employment of compensation and invalid pensioners",
         "A civil pensioner who retired on compensation or invalid pension or gratuity and was re-employed on or "
         "before 31.12.2003 may count the past civil service, subject to the conditions in the rule."),
    20: ("Re-employed ex-servicemen",
         "An ex-serviceman re-employed in a civil post on or before 31.12.2003 may opt either to retain the "
         "military pension and draw a separate civil pension, or to count military service as qualifying "
         "service and forgo the military pension."),
    21: ("Leave and extraordinary leave",
         "All leave with leave salary and all extraordinary leave granted on medical certificate counts as "
         "qualifying service; extraordinary leave granted for other reasons counts only where the rule so "
         "provides."),
    22: ("Departmental training",
         "Departmental training undergone before regular appointment to a Group 'C' post, during which pay, "
         "stipend or a nominal allowance was drawn, counts as qualifying service."),
    23: ("Suspension",
         "Suspension counts as qualifying service where the Government servant is fully exonerated, or where a "
         "minor penalty is imposed and the competent authority so directs."),
    24: ("Dismissal or removal",
         "Dismissal or removal from service entails forfeiture of all past service."),
    25: ("Reinstatement after dismissal or removal",
         "A Government servant reinstated on appeal or review regains the past service, and the period out of "
         "service counts as qualifying service to the extent the competent authority directs."),
    26: ("Resignation, including technical resignation",
         "Ordinary resignation forfeits past service; a technical resignation submitted with proper permission "
         "to take up another qualifying appointment does not."),
    27: ("Interruptions that do not forfeit service",
         "Lists the interruptions that are condoned: authorised leave, suspension followed by reinstatement, "
         "and interruptions beyond the Government servant's control, among others."),
    28: ("Condonation of interruption",
         "Unless the Service Book records otherwise, an interruption between two spells of civil service is "
         "condoned and the pre-interruption service qualifies."),
    29: ("Foreign service and qualifying service",
         "A Government servant on foreign service to the United Nations, IMF, World Bank, ADB or Commonwealth "
         "Secretariat may either pay pension contribution and count the period, or not count it."),
    30: ("Verification of qualifying service",
         "The Head of Office, in consultation with the Accounts Officer, must verify qualifying service twice: "
         "on confirmation, and again 5 years before superannuation (18 years of service is also verified under "
         "the rule)."),
    31: ("Emoluments",
         "'Emoluments' means basic pay as defined in FR 9(21)(a)(i) drawn immediately before retirement or "
         "death, plus non-practising allowance for medical officers; a stagnation increment counts. Dearness "
         "allowance is not part of emoluments for pension, but is part of emoluments for gratuity under the "
         "second proviso to Rule 45(6)."),
    32: ("Average emoluments",
         "Average emoluments is the average of the emoluments drawn during the last ten months of service; "
         "where the emoluments were reduced during those ten months otherwise than as a penalty, the average is "
         "taken as provided in the rule."),
    33: ("Superannuation pension",
         "Granted under Rule 44 to a Government servant who retires on attaining the age of superannuation or on "
         "the expiry of an approved extension of service."),
    34: ("Retiring pension",
         "Granted on retirement before superannuation, whether on voluntary retirement under Rule 43 or FR 56, "
         "on premature retirement by the Government, or under a special voluntary retirement scheme."),
    35: ("Pension on absorption in a State Government",
         "A Government servant permitted to be absorbed in a State Government is deemed to have retired from the "
         "date of absorption, subject to the conditions in the rule."),
    36: ("Pension on absorption in a PSU, corporation or autonomous body",
         "On absorption in a public sector undertaking, corporation or autonomous body owned or controlled by "
         "the Central or a State Government, the employee is deemed to have retired and the pensionary benefits "
         "are regulated as the rule provides."),
    37: ("En-masse transfer on conversion of a department into a PSU",
         "Governs transfer of staff where a Government Department is converted into a public sector undertaking. "
         "The 2025 amendment (G.S.R. 340(E) dated 22.05.2025) makes dismissal, removal or retrenchment from the "
         "PSU for subsequent misconduct a ground for forfeiture of the retirement benefits earned in Government "
         "service, subject to review by the administrative Ministry; the 2026 amendment (G.S.R. 775(E) dated "
         "02.09.2026) keeps non-opting erstwhile Ordnance Factory Board employees, other than OF Schools and OF "
         "Hospitals, on deemed deputation to the DPSUs on foreign-service terms without deputation allowance "
         "until retirement."),
    38: ("Conversion of a department into an autonomous body",
         "Mirrors Rule 37 for conversion of a Government Department into a Central autonomous body, with the "
         "conditions on combined service set out in the rule."),
    39: ("Invalid pension",
         "Granted where a Government servant retires on permanent bodily or mental infirmity certified in "
         "Format 6, and protected by the conditions in the rule."),
    40: ("Compulsory retirement pension",
         "A Government servant compulsorily retired as a penalty may be granted pension and gratuity at not less "
         "than two-thirds and not more than the full superannuation pension and gratuity admissible."),
    41: ("Compassionate allowance",
         "Where dismissal or removal forfeits pension and gratuity, the competent authority may sanction a "
         "compassionate allowance in deserving cases, not exceeding two-thirds of the pension or gratuity that "
         "would have been admissible."),
    42: ("Premature retirement after 30 years",
         "Corresponds to old Rule 48(1)(b): after 30 years' qualifying service the Appointing Authority may "
         "require a Government servant to retire, with three months' notice or pay in lieu."),
    43: ("Voluntary retirement after 20 years",
         "Corresponds to old Rule 48-A: after 20 years' qualifying service a Government servant may retire "
         "voluntarily, with three months' notice; the three-month rounding rule does not apply, so 19 years 9 "
         "months is not enough."),
    44: ("Amount of pension and service gratuity",
         "A Government servant retiring under Rules 33 to 39 after not less than 10 years' qualifying service "
         "gets 50% of emoluments or average emoluments, whichever is more beneficial, subject to a minimum of "
         "Rs. 9,000 and a maximum of Rs. 1,25,000 a month; 9 years 9 months rounds up to 10 years. Under Rule "
         "44(2) a servant who does not qualify for pension gets a service gratuity of half a month's emoluments "
         "for every completed six-monthly period. Sub-rule (6) adds additional pension of 20%, 30%, 40%, 50% "
         "and 100% on attaining 80, 85, 90, 95 and 100 years."),
    45: ("Retirement gratuity and death gratuity",
         "Retirement gratuity (Rule 45(1)(a)): with five years' qualifying service, one-fourth of emoluments for "
         "each completed six-monthly period, subject to a maximum of 16 and a half times emoluments. Death "
         "gratuity (Rule 45(1)(b)): 2 times emoluments below 1 year, 6 times for 1 to under 5 years, 12 times "
         "for 5 to under 11 years, 20 times for 11 to under 20 years, and half of emoluments for every completed "
         "six-monthly period beyond 20 years, subject to a maximum of 33 times. Both are capped at Rs. 25,00,000 "
         "and rounded up to the next rupee; 4 years 9 months counts as five years."),
    46: ("Nominations",
         "A Government servant must make a nomination in Form 3 on initial appointment, conferring the right to "
         "receive retirement and death gratuity on one or more persons, stating shares where there is more than "
         "one."),
    47: ("Persons to whom gratuity is payable",
         "Gratuity is paid to the nominee; where no valid nomination subsists, equally to the family members in "
         "clauses (i) to (v) of the Explanation to Rule 45(6), then to the remaining family members, and "
         "otherwise as the rule directs."),
    48: ("Debarring a claimant charged with murder or abetment",
         "Where a claimant is charged with murdering, or abetting the murder or suicide of, the Government "
         "servant, the share is suspended until the proceedings conclude, subject to the safeguards in the "
         "rule."),
    49: ("Lapse of gratuity",
         "Where a Government servant dies leaving no family and no valid nomination, the gratuity lapses to the "
         "Government unless a claimant produces a succession certificate or other proof as the rule allows."),
    50: ("Family pension",
         "Ordinary family pension is 30% of pay subject to a minimum of Rs. 9,000 and a maximum of Rs. 75,000 a "
         "month; enhanced family pension is 50% subject to the same floor and a ceiling of Rs. 1,25,000, payable "
         "for 10 years where death occurs in service, or for 7 years or until the pensioner would have attained "
         "67 years where death occurs after retirement, whichever is earlier."),
    51: ("Missing employees and pensioners",
         "Where an employee, pensioner or family pensioner goes missing, family pension and retirement gratuity "
         "are released after six months from the date of the FIR and death gratuity after seven years, on the "
         "conditions in the rule."),
    52: ("Dearness relief",
         "Dearness relief is paid on pension and family pension at the rates the Central Government notifies "
         "from time to time; it is not part of the definition of pension in Rule 3."),
    53: ("Pension cases to be processed online",
         "Unless exempted by a general or special order, pension cases are processed through Bhavishya or "
         "e-HRMS, and Form 6-A is submitted online."),
    54: ("Monthly list of retiring employees",
         "By the 15th of every month the Head of Department prepares a list of employees retiring within the "
         "next 15 months and sends it to the Accounts Officer."),
    55: ("No Demand Certificate from the Directorate of Estates",
         "At least one year before superannuation the Head of Office sends the accommodation details of "
         "allottees to the Directorate of Estates for a No Demand Certificate."),
    56: ("Preparatory work one year before superannuation",
         "Every Head of Office must begin the preparatory work for a superannuation pension case one year before "
         "the date of superannuation."),
    57: ("Three stages of preparatory work",
         "The one-year preparatory work is done in three stages — at 8 months, at 4 months and at the point of "
         "forwarding — and each stage has the checklist set out in the rule."),
    58: ("Form 6-A for non-superannuation retirements",
         "An employee retiring for reasons other than superannuation submits the consolidated Form 6-A "
         "immediately after the retirement is approved or takes effect."),
    59: ("Form 7, check-list and calculation sheet",
         "The Head of Office completes Part I of Form 7 with the check-list and the calculation sheet not later "
         "than four months before superannuation."),
    60: ("Forwarding papers to the Accounts Officer",
         "The Head of Office forwards Form 6-A, Form 7 and the covering letter in Format 10 with the Service "
         "Book to the Accounts Officer not later than four months before superannuation."),
    61: ("Events after forwarding the papers",
         "Any event or Government due coming to notice after the papers are forwarded under Rule 60 must be "
         "reported promptly to the Accounts Officer."),
    62: ("Provisional pension and provisional gratuity",
         "Where the PPO is delayed for reasons other than disciplinary proceedings, the Head of Office sanctions "
         "100% provisional pension and 100% provisional gratuity."),
    63: ("Authorisation of the PPO by the Accounts Officer",
         "The Accounts Officer verifies emoluments for the 24 months before retirement and issues the PPO not "
         "later than two months before superannuation."),
    64: ("Deputation cases",
         "Where the retiring employee is on deputation to another Central Government Department, the borrowing "
         "Department processes the case; State deputation and foreign service follow the rule."),
    65: ("Interest on delayed pension, family pension or gratuity",
         "Interest at the GPF rate is payable where pension, family pension or gratuity is delayed by "
         "administrative lapse, for the period of delay beyond the prescribed time."),
    66: ("No revision to the disadvantage of the pensioner",
         "Subject to Rules 7 and 8, a pension or family pension finally authorised cannot be revised to the "
         "disadvantage of the pensioner except on the grounds the rule allows."),
    67: ("Government dues recoverable",
         "Only specified Government dues — licence fee, damages and utility charges for accommodation, HBA and "
         "conveyance advances, and overpayments of pay or leave salary — may be recovered from gratuity."),
    68: ("Withholding 10% for unassessed licence fee",
         "Where licence fee is unassessed, 10% of the gratuity is withheld, and the Directorate of Estates must "
         "issue the No Demand Certificate within the time fixed by the rule."),
    69: ("Assessment of non-accommodation dues",
         "Assessment of Government dues other than accommodation starts one year before superannuation and must "
         "be completed eight months before it."),
    70: ("Retirement order",
         "The retirement notification or office order is issued within one week of retirement, and failure to "
         "issue it does not entitle the employee to continue in service."),
    71: ("Death in service: immediate duty of the Head of Office",
         "On credible information of death in service, and without waiting for a death certificate, the Head of "
         "Office identifies eligible family members, starts the claim and moves the case immediately."),
    72: ("Verification of claims on death in service",
         "The Head of Office accepts unverified service from Service Book entries, verifies emoluments for up to "
         "one year before death and completes the determination."),
    73: ("Forwarding death-in-service papers",
         "Family pension is determined within one month despite an incomplete Service Book, and provisional death "
         "gratuity is paid immediately on the basis available."),
    74: ("Provisional family pension and death gratuity",
         "Within one month of receiving the claims, the Head of Office forwards the papers, holding over at most "
         "10% of the gratuity for unassessed dues, and sanctions provisional family pension and provisional "
         "death gratuity."),
    75: ("Authorisation by the Accounts Officer on death in service",
         "The Head of Office sanctions and draws provisional family pension within 15 days of the claim, and the "
         "Accounts Officer authorises the Family Pension Payment Order and gratuity."),
    76: ("Recovery of Government dues from death gratuity",
         "Only the Government dues specified in Rule 68 may be adjusted against death gratuity; private debts "
         "are not."),
    77: ("Reference to the Directorate of Estates",
         "The Head of Office writes to the Directorate of Estates within seven days and withholds 10% of the "
         "death gratuity for one month pending the reply."),
    78: ("Death in service on deputation",
         "Where the employee was on Central deputation the borrowing Department processes the claim; on State "
         "deputation or foreign service the parent Central Department does."),
    79: ("Family pension to a spouse named in the PPO",
         "Where the spouse or another authorised family member is already named in the PPO, that person submits "
         "Form 12 with the death certificate for family pension."),
    80: ("Authorisation of family pension and residuary gratuity",
         "The Accounts Officer authorises payment within one month of the sanction in Format 13, the CPAO issues "
         "the Special Seal within ten days and the Pension Disbursing Authority pays within fifteen days."),
    81: ("Commencement of pension and family pension",
         "Pension is payable from the date the employee ceases to be borne on the establishment; family pension "
         "is payable from the day following the death."),
    82: ("Payment in rupees in India",
         "All pensions and gratuities under these rules are payable in Indian rupees in India."),
    83: ("Payment of gratuity and monthly pension",
         "Gratuity is paid in a lump sum; monthly pension is paid on or after the last working day of the month, "
         "with March paid on 1 April or the preceding working day."),
    84: ("Application of other rules",
         "The Central Government Treasury Rules, the CCS (Commutation of Pension) Rules, 1981 (restoration of "
         "commuted pension after 15 years) and the Payment of Arrears of Pension rules apply to the extent the "
         "rule provides."),
    85: ("Interpretation",
         "Where a doubt arises on the interpretation of these rules, the decision of the Central Government "
         "(DoPPW, or DoPT where specified) is final."),
    86: ("Power to relax",
         "A Ministry or Department may relax a rule to relieve undue hardship in a particular case, for recorded "
         "reasons, with the prior concurrence of DoPPW or DoPT."),
    87: ("Repeal and saving",
         "Repeals the CCS (Pension) Rules, 1972 and saves nominations, declarations, orders and pending "
         "proceedings made or begun under them."),
}

ABBREVIATIONS = [
    ("C&AG", "Comptroller and Auditor-General of India"),
    ("CCS", "Central Civil Services"),
    ("CPAO", "Central Pension Accounting Office"),
    ("CPF", "Contributory Provident Fund"),
    ("DA", "Dearness Allowance (serving employees)"),
    ("DDO", "Drawing and Disbursing Officer"),
    ("DoE", "Department of Expenditure"),
    ("DoPPW", "Department of Pension and Pensioners' Welfare"),
    ("DoPT", "Department of Personnel and Training"),
    ("DR", "Dearness Relief (pensioners)"),
    ("DPSU", "Departmental Public Sector Undertaking"),
    ("e-HRMS", "electronic Human Resource Management System"),
    ("e-PPO", "electronic Pension Payment Order"),
    ("EOL", "Extraordinary Leave"),
    ("FR", "Fundamental Rules, 1922"),
    ("GPF", "General Provident Fund"),
    ("GSR", "General Statutory Rules (Gazette notification number)"),
    ("HBA", "House Building Advance"),
    ("HoO / HoD", "Head of Office / Head of Department"),
    ("MCQ / MSQ", "Multiple-choice question / multiple-select question"),
    ("NDC", "No Demand Certificate"),
    ("NPA", "Non-Practising Allowance"),
    ("O.M.", "Office Memorandum"),
    ("OPB / OFB", "Ordnance Parachute Factory / Ordnance Factory Board"),
    ("PAO", "Pay and Accounts Officer"),
    ("PDA", "Pension Disbursing Authority"),
    ("PPO", "Pension Payment Order"),
    ("PSA", "Pension Sanctioning Authority"),
    ("PSU", "Public Sector Undertaking"),
    ("QS", "Qualifying Service"),
    ("SMP", "Six-Monthly Period (one completed six months of qualifying service)"),
    ("UPSC", "Union Public Service Commission"),
]

# (label, formula, notes) — every figure recomputed at build time in the gate
FORMULAE = [
    ("Emoluments (Rule 31)",
     "Basic pay (FR 9(21)(a)(i)) + NPA, if any",
     "Stagnation increment counts. DA is NOT part of emoluments for pension."),
    ("Average emoluments (Rule 32)",
     "(sum of pay x months, last 10 months) / 10",
     "Compare with last-drawn emoluments; pension uses whichever is more beneficial."),
    ("Pension (Rule 44(1))",
     "50% x max(emoluments, average emoluments)",
     "Floor Rs. 9,000; ceiling Rs. 1,25,000 per month. 10 years' QS needed."),
    ("Service gratuity (Rule 44(2))",
     "1/2 x emoluments x completed six-monthly periods",
     "Emoluments here include DA. No pension is payable with it."),
    ("Retirement gratuity (Rule 45(1)(a))",
     "1/4 x emoluments x completed six-monthly periods",
     "Cap 16.5 x emoluments; overall ceiling Rs. 25,00,000. Five years' QS (4 y 9 m counts)."),
    ("Death gratuity (Rule 45(1)(b))",
     "Multiplier x emoluments (table); beyond 20 years, 1/2 x emoluments x six-monthly periods",
     "2x below 1 y; 6x 1-<5 y; 12x 5-<11 y; 20x 11-<20 y; max 33x. Ceiling Rs. 25,00,000."),
    ("Additional pension (Rule 44(6))",
     "Pension + 20% / 30% / 40% / 50% / 100%",
     "On attaining 80 / 85 / 90 / 95 / 100 years."),
    ("Family pension (Rule 50)",
     "30% of pay (ordinary); 50% (enhanced)",
     "Floor Rs. 9,000; ceilings Rs. 75,000 (ordinary) and Rs. 1,25,000 (enhanced)."),
    ("Rounding",
     "Round every rupee figure UP to the next rupee",
     "Rule 44(9) and the second proviso to Rule 45(1). Never round down."),
]

SOURCES = [
    ("CCS (Pension) Rules, 2021 — parent notification",
     "G.S.R. 868(E), Gazette of India (Extraordinary), Part II, Sec. 3(i)", "20.12.2021"),
    ("CCS (Pension) Amendment Rules, 2022",
     "G.S.R. 770(E) — Rule 8(1) substituted, Rule 8(6A) inserted", "07.10.2022"),
    ("CCS (Pension) Amendment Rules, 2024",
     "G.S.R. 410(E) — single Form 6-A, nine forms merged (in force after 120 days, i.e. 13.11.2024)", "16.07.2024"),
    ("CCS (Pension) Amendment Rules, 2025",
     "G.S.R. 340(E) — Rule 37(29)(c), forfeiture on PSU dismissal", "22.05.2025"),
    ("CCS (Pension) Amendment Rules, 2026",
     "G.S.R. 775(E) — Rule 37(7) proviso, non-opting OFB staff on deemed deputation", "02.09.2026"),
    ("Enhancement of retirement and death gratuity ceiling",
     "O.M. No. 28/03/2024-P&PW(B)/Gratuity/9559 (Rs. 20 lakh to Rs. 25 lakh, w.e.f. 01.01.2024)", "30.05.2024"),
    ("Dearness Allowance, 60% w.e.f. 01.01.2026",
     "DoE O.M. No. 1/1(i)/2026-E.II(B)", "22.04.2026"),
    ("Dearness Allowance, 63% w.e.f. 01.07.2026",
     "DoE O.M. No. 1/2(i)/2026-E.II(B)", "29.10.2026"),
]

# Fixes applied by the v10 build, in the order a reader should know them.
CHANGELOG = [
    ("Architecture", "Re-keyed all 490 items to the 14 statutory chapters of G.S.R. 868(E); printed chapters now "
                     "equal statutory chapters and every rule sits in its own chapter."),
    ("Cues", "Rebuilt 264 truncated Cues. A rule card (one per rule, 87 in all) now carries the rule summary; "
             "each item carries a one-line Cue derived from its own key proposition, so no Cue is cut and no two "
             "items repeat a Cue."),
    ("Stems", "Rewrote the 61 items whose stem asked a different question from the one the options answered."),
    ("MSQ", "Relabelled the 36 items that carried a single key as MCQ, so the MCQ/MSQ split is now honest."),
    ("Arithmetic", "Recomputed every calculation item with DA as a build parameter (63% w.e.f. 01.07.2026), a "
                   "four-line STEPS box that shows the actual arithmetic, and ceil() rounding as Rule 44(9) and "
                   "the second proviso to Rule 45(1) require."),
    ("Citations", "Cover and appendix now lead with G.S.R. 868(E), date every amendment, and cite the gratuity "
                  "ceiling as O.M. dated 30.05.2024 (w.e.f. 01.01.2024)."),
    ("Corrections", "Applied the 12 verified errata: service gratuity moved to Rule 44(2); 33x death-gratuity cap "
                    "added; All India Services exclusion moved to Rule 2(e); Rule 3(2) restricted to the Fundamental "
                    "Rules, 1922; Rules 86-87 described as original Chapter XIV, not 'added'."),
    ("Rationales", "Every option explanation now quotes the option it explains and names the trap class, instead "
                   "of a bare 'matches Rule N'."),
    ("Typography", "9 pt on 12 pt leading (was 6.4 pt on 8.2 pt), hanging-indent options, no decorative notes "
                   "column, one page-numbering system, no orphaned headings."),
    ("Navigation", "Contents with page numbers, rule index, formula sheet, abbreviations, source list with dates, "
                   "errata and changelog pages, answer grid, and a bookmark tree in the PDF."),
]

def fmt(value: int) -> str:
    """Indian digit grouping for the build parameters quoted in the front matter."""
    s = str(abs(int(value)))
    sign = "-" if value < 0 else ""
    if len(s) <= 3:
        return sign + s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    if head:
        parts.insert(0, head)
    return sign + "Rs. " + ",".join(parts) + "," + tail


def _load_errata() -> list[dict]:
    """Read the verified errata register so the erratum page cannot drift from it."""
    import os, re

    path = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", "..",
                                         "CCS_PENSION_V9_ERRATA.md"))
    if not os.path.exists(path):
        return []
    text = open(path, encoding="utf-8").read()

    def tidy(chunk: str, limit: int = 230) -> str:
        t = re.sub(r"\s+", " ", chunk or "")
        t = re.sub(r"^[>:\s]+", "", t).strip()
        t = t.replace("**", "").replace("*", "").replace("`", "")
        if len(t) > limit:
            t = t[:limit].rsplit(" ", 1)[0].rstrip(" ,;") + " …"
        return t

    out = []
    for block in re.split(r"\n##\s+", text):
        m = re.match(r"(E-\d+)\s*·\s*(.+?)\s*—\s*\*\*(P\d)\*\*", block.strip())
        if not m:
            continue
        body = block.strip()
        sections = dict(re.findall(r"\*\*([^*\n]+?):\*\*\s*(.+?)(?=\n\s*\*\*|\n---|\n##|\Z)",
                                   body, re.S))
        low = {k.lower(): v for k, v in sections.items()}
        was = (low.get("as printed") or low.get("actual") or low.get("what the corpus shows")
               or low.get("where") or "")
        now = (low.get("should read") or low.get("what is true and should be kept")
               or low.get("replacement action") or low.get("authority") or "")
        if not now:
            now = low.get("why it matters", "")
        out.append({"id": m.group(1), "title": m.group(2).strip(), "priority": m.group(3),
                    "was": tidy(was), "now": tidy(now)})
    return out


ERRATA = _load_errata()

# Dates inside the rules that decide cases — distinct from the instrument dates
# in SOURCES, and listed so that every date in the book is checkable.
KEY_DATES = [
    ("31.12.2003", "Last date for a Government servant to have been appointed for the 2021 Rules to apply",
     "Rule 2, application and cut-off"),
    ("01.04.2004", "Start of the National Pension System for Central Government recruits",
     "Rule 2 read with the NPS notification"),
    ("01.01.2005", "Cut-off used for counting past service in some absorbed-service cases",
     "Rule 37, en-masse transfer"),
    ("01.01.2024", "Effective date of the Rs. 25,00,000 retirement and death gratuity ceiling",
     "Gratuity Ceiling O.M. dated 30.05.2024"),
    ("01.01.2026", "Dearness relief at 60 per cent of basic pension",
     "DoE O.M. dated 22.04.2026"),
    ("01.07.2026", "Dearness relief at 63 per cent of basic pension — the rate used in this edition",
     "DoE O.M. No. 1/2(i)/2026-E.II(B) dated 29.10.2026"),
]
