# legal_agent.py — Ananya · Legal & Trademark.
# Deterministic, sector-aware India checklists pointing at official portals.
# INFORMATION ONLY — not legal advice, no representation, no filings made.
# Every filing needs explicit founder approval and, where flagged, a
# licensed advocate/CA. Costs are labelled estimates to verify on portals.
# LLM may enrich recommendation/next_actions wording only.
from app.integrations.llm_provider import LLMProvider
from app.agents.quality import provenance
from app.schemas.legal import (
    ChecklistItem, ComplianceItem, ContractItem, CostItem, EntityOption,
    LegalReport, LegalRequest, TrademarkPlan,
)

CAPABILITIES = ["entity_comparison", "registration_checklist_india",
                "trademark_search_plan", "compliance_calendar",
                "contracts_checklist", "ip_ownership", "dpdp_privacy_checklist",
                "cost_estimates", "official_portal_pointers"]

DISCLAIMER = ("Information only — not legal advice and not a lawyer-client relationship. "
              "StartPilot does not file anything or represent you. Verify every step on the "
              "official portal linked, get founder approval before any filing, and consult a "
              "licensed advocate/CA before incorporating, filing a trademark, or signing contracts.")


def _sector_flags(req: LegalRequest) -> dict:
    text = " ".join([req.sector, req.pitch, req.solution, req.customer,
                     req.revenue_model]).lower()
    has = lambda *words: any(w in text for w in words)  # noqa: E731
    return {
        "food": req.sells_food or has("food", "restaurant", "tiffin", "cloud kitchen",
                                      "bakery", "snacks", "beverage", "kirana"),
        "edtech": has("edtech", "education", "student", "college", "course", "tutor"),
        "marketplace": has("marketplace", "buy", "sell", "rent", "e-commerce", "ecommerce", "d2c"),
        "fintech": has("fintech", "finance", "payment", "lending", "loan", "insurance", "trading"),
        "health": has("health", "clinic", "doctor", "pharmacy", "medical", "wellness"),
    }


class LegalAgent:
    agent_name = "legal"

    def __init__(self, llm_provider: LLMProvider | None = None) -> None:
        self._llm = llm_provider

    async def run(self, req: LegalRequest) -> LegalReport:
        name = req.idea_name or "Your startup"
        flags = _sector_flags(req)
        multi = req.founders >= 2
        raising = any(w in (req.funding_need or "").lower()
                      for w in ("pre-seed", "seed", "grant", "investor", "raise", "funding"))

        entities = [
            EntityOption(
                name="Sole Proprietorship", best_for="Solo, pre-revenue testing",
                pros=["Cheapest and fastest to start", "No MCA incorporation", "Simple tax filing as individual"],
                cons=["Unlimited personal liability", "Cannot raise equity", "Weak brand/IP separation"],
                setup_cost_estimate="₹0–₹2,000 (estimate: Udyam/GST are free; Shops Act fee varies by state)",
                annual_compliance="Low — income-tax return, GST returns if registered",
                liability="Unlimited (personal assets at risk)", fundraising="No equity; loans only"),
            EntityOption(
                name="Partnership Firm", best_for="2+ founders testing together, low budget",
                pros=["Simple partnership deed", "Shared costs and skills"],
                cons=["Unlimited joint liability", "Disputes can dissolve the firm", "Cannot raise equity cleanly"],
                setup_cost_estimate="₹2,000–₹8,000 (estimate: deed drafting + optional registration)",
                annual_compliance="Low — firm ITR, GST if registered",
                liability="Unlimited, joint and several", fundraising="No equity; loans only"),
            EntityOption(
                name="LLP (Limited Liability Partnership)",
                best_for="2+ founders wanting liability protection without VC plans",
                pros=["Limited liability", "Lower compliance than Pvt Ltd", "Separate legal identity"],
                cons=["Cannot issue equity shares to investors", "Conversion later takes effort"],
                setup_cost_estimate="₹6,000–₹15,000 (estimate: MCA fees + professional help; verify on MCA21)",
                annual_compliance="Moderate — annual return + statement of accounts on MCA21",
                liability="Limited to contribution", fundraising="Partner capital/debt; no VC equity"),
            EntityOption(
                name="Private Limited Company",
                best_for="Startups planning to raise, hire, or scale",
                pros=["Limited liability", "Equity fundraising + ESOPs possible", "Most trusted by investors/customers"],
                cons=["Highest compliance and cost", "2 directors minimum", "Annual audits/filings even if dormant"],
                setup_cost_estimate="₹8,000–₹25,000 (estimate: SPICe+ fees + professional help; verify on MCA21)",
                annual_compliance="High — board meetings, AOC-4/MGT-7, audit, ITR",
                liability="Limited to shareholding", fundraising="Equity, convertible notes, ESOPs"),
            EntityOption(
                name="OPC (One Person Company)", best_for="Solo founder wanting limited liability",
                pros=["Limited liability for one founder", "Separate legal identity"],
                cons=["Only one shareholder; nominee required", "Must convert if turnover/capital crosses limits", "Investors usually ask to convert"],
                setup_cost_estimate="₹8,000–₹20,000 (estimate: MCA fees + professional help; verify on MCA21)",
                annual_compliance="Moderate-high — similar filings to Pvt Ltd, some relaxations",
                liability="Limited", fundraising="Limited until converted to Pvt Ltd"),
        ]

        if raising or req.stage.lower() in ("revenue", "scaling", "pilot users"):
            recommended = "Private Limited Company" if multi else "OPC (One Person Company)"
            why = ("you signal fundraising/growth, which needs an equity-ready structure"
                   if multi else "solo founder with growth intent — OPC now, convert before raising")
        elif multi:
            recommended = "LLP (Limited Liability Partnership)"
            why = "2+ founders pre-revenue: liability protection without Pvt Ltd compliance load"
        else:
            recommended = "Sole Proprietorship"
            why = "solo and pre-revenue: cheapest legal way to test; upgrade when revenue/raising starts"

        recommendation = (
            f"For {name} at '{req.stage}' stage with {req.founders} founder(s), start with "
            f"{recommended} — {why}. Do the free steps first (Udyam, trademark search, "
            f"Startup India/DPIIT check), and only pay for incorporation/filing after founder "
            f"approval and a quick advocate/CA review. Nothing here is filed for you.")

        checklist = [
            ChecklistItem(step="Trademark + name search before printing anything",
                          portal="IP India (Trade Marks Registry)", url="https://ipindia.gov.in",
                          when="First, before branding spend",
                          note="Search wordmark + phonetic variants in your classes; also MCA name search if incorporating."),
            ChecklistItem(step="Incorporate / register the entity (if chosen)",
                          portal="MCA21", url="https://www.mca.gov.in",
                          when="When revenue, hiring, or fundraising is near",
                          note="SPICe+ for Pvt Ltd/OPC, FiLLiP for LLP. DSC + DIN needed. Founder approval required."),
            ChecklistItem(step="Udyam (MSME) registration — free",
                          portal="Udyam Registration", url="https://udyamregistration.gov.in",
                          when="Right after entity/PAN exists",
                          note="Free on the official portal only; beware look-alike paid sites."),
            ChecklistItem(step="Startup India recognition (DPIIT) — check eligibility",
                          portal="Startup India", url="https://www.startupindia.gov.in",
                          when="After incorporation (Pvt Ltd/LLP/partnership)",
                          note="Needed for tax-holiday/angel-tax benefits; proprietorships are not eligible."),
            ChecklistItem(step="GST registration when threshold/need triggers",
                          portal="GST Portal", url="https://www.gst.gov.in",
                          when="Turnover threshold, inter-state sales, or marketplace selling",
                          note="Services ₹20L / goods ₹40L thresholds are general guidance — verify current rules on gst.gov.in."),
            ChecklistItem(step="Shops & Establishments licence",
                          portal="State labour department portal (e.g. Maharashtra Shops Act)",
                          url="", when="When you have a physical office/shop in your state",
                          note="State-specific; search your state portal — fees and timelines vary."),
            ChecklistItem(step="Business bank account + PAN/TAN in entity name",
                          portal="Your bank / Income Tax e-filing", url="https://www.incometax.gov.in",
                          when="Immediately after incorporation",
                          note="Keep personal and business money separate from day one."),
        ]
        if flags["food"]:
            checklist.insert(3, ChecklistItem(
                step="FSSAI licence/registration for food business",
                portal="FoSCoS (FSSAI)", url="https://foscos.fssai.gov.in",
                when="Before selling any food item",
                note="Basic registration vs state/central licence depends on turnover/scale — check FoSCoS. Selling food without FSSAI is an offence."))
        if flags["fintech"]:
            checklist.append(ChecklistItem(
                step="RBI/SEBI/IRDAI regulated-activity check",
                portal="RBI", url="https://www.rbi.org.in",
                when="Before touching payments, lending, or investments",
                note="Most fintech activities need a licence or a licensed partner. Do not launch first — get regulated advice."))
        if flags["health"]:
            checklist.append(ChecklistItem(
                step="Clinical Establishments / drug licence check",
                portal="State health authority / CDSCO", url="https://cdsco.gov.in",
                when="Before any clinical, pharmacy, or diagnostic service",
                note="Telemedicine, pharmacy and diagnostics each have specific rules — verify with state authority."))

        classes = ["Class 42 — software / SaaS / technology services"]
        if flags["marketplace"]:
            classes.append("Class 35 — advertising, business management, online marketplace services")
        if flags["edtech"]:
            classes.append("Class 41 — education and training services")
        if flags["food"]:
            classes.append("Class 43 — food and drink services (and Class 30/32 for packaged food/drink goods)")
        if flags["fintech"]:
            classes.append("Class 36 — financial services")
        if flags["health"]:
            classes.append("Class 44 — medical/health services")
        trademark = TrademarkPlan(
            name=name, classes=classes,
            risk_notes=[
                f"'{name}' may be descriptive or already in use — only the official search + an advocate's opinion can judge registrability.",
                "Similar-sounding marks in the same class are the commonest objection (Section 11).",
                "Filing is not approval: examination, possible objection/hearing, then journal publication and opposition window.",
                "Using ™ before registration is common; ® only after the mark is actually registered.",
            ],
            search_steps=[
                "IP India public search (ipindia.gov.in → Trade Marks → Public Search): exact name, phonetic variants, in each class above.",
                "Google + app stores + domain search for identical/similar names in the same business.",
                "MCA21 company-name search if you plan to incorporate under this name.",
                "Screenshot/save search results with dates before spending on branding.",
                "Founder approval + advocate review before filing Form TM-A (startup/MSME fee concession may apply with DPIIT/Udyam proof — verify current fee).",
            ],
            domain_social_checklist=[
                f"Domain: {name.lower().replace(' ', '')}.in / .com / .co.in availability",
                "Instagram, LinkedIn, X, YouTube handles with the same name",
                "WhatsApp Business display name and UPI ID consistency",
                "Reserve handles even before filing — squatting is cheap to prevent, costly to undo",
            ])

        calendar = [
            ComplianceItem(item="Income-tax return (entity/individual)", frequency="Annual",
                           portal="Income Tax e-filing", url="https://www.incometax.gov.in",
                           applies_when="Always", note="Due dates change yearly — check portal."),
            ComplianceItem(item="GST returns (GSTR-1 / GSTR-3B)", frequency="Monthly/quarterly",
                           portal="GST Portal", url="https://www.gst.gov.in",
                           applies_when="Only if GST-registered", note="Nil returns still required if registered."),
            ComplianceItem(item="MCA annual filings (AOC-4, MGT-7 / LLP Form 11 & 8)",
                           frequency="Annual", portal="MCA21", url="https://www.mca.gov.in",
                           applies_when="Pvt Ltd / OPC / LLP only", note="Late fees accrue daily — calendar reminders essential."),
            ComplianceItem(item="TDS returns", frequency="Quarterly",
                           portal="TRACES / Income Tax", url="https://www.tdscpc.gov.in",
                           applies_when="When paying salaries, rent, contractors above thresholds",
                           note="Deduct-deposit-file cycle; CA help recommended."),
            ComplianceItem(item="Trademark renewal", frequency="Every 10 years",
                           portal="IP India", url="https://ipindia.gov.in",
                           applies_when="After registration", note="Diary the renewal well before expiry."),
            ComplianceItem(item="DPIIT/Startup India updates", frequency="As applicable",
                           portal="Startup India", url="https://www.startupindia.gov.in",
                           applies_when="If recognised", note="Keep recognition details current for benefits."),
        ]
        if flags["food"]:
            calendar.append(ComplianceItem(
                item="FSSAI licence renewal + annual return (Form D1/D2 as applicable)",
                frequency="Annual / per licence validity", portal="FoSCoS (FSSAI)",
                url="https://foscos.fssai.gov.in", applies_when="Food businesses",
                note="Renew before expiry; display licence at premises/app."))

        contracts = [
            ContractItem(name="Founders' agreement", priority="P0",
                         purpose="Equity split, vesting, roles, IP assignment, exit — before it gets awkward",
                         when="Before building/revenue, even between friends"),
            ContractItem(name="IP assignment from every contributor", priority="P0",
                         purpose="Code/design/content created for the startup belongs to the entity",
                         when="At joining; retro-sign for past work"),
            ContractItem(name="Terms of Service + Privacy Policy", priority="P0",
                         purpose="User rules, liability limits, refunds, data use (DPDP-aligned)",
                         when="Before public launch / first user data"),
            ContractItem(name="Customer/vendor agreement or order terms", priority="P1",
                         purpose="Scope, payment terms, delivery, dispute resolution",
                         when="First paying customer or vendor"),
            ContractItem(name="Employee/intern offer letter + NDA", priority="P1",
                         purpose="Role, stipend/salary, confidentiality, IP clause",
                         when="First hire/intern"),
            ContractItem(name="Payment/refund & cancellation policy", priority="P1",
                         purpose="Required by payment gateways and consumer rules",
                         when="Before accepting online payments"),
        ]
        if flags["marketplace"]:
            contracts.append(ContractItem(
                name="Seller/partner onboarding terms + grievance officer",
                priority="P0", when="Before onboarding third-party sellers",
                purpose="Marketplace liability, listing rules, consumer-protection e-commerce duties"))
        if flags["edtech"]:
            contracts.append(ContractItem(
                name="Student/parent consent + refund terms", priority="P1",
                when="Before enrolling students (minors need guardian consent)",
                purpose="Course terms, refund policy, minor-data safeguards"))

        ip = [
            "Trademark protects the brand name/logo; copyright protects code/content automatically on creation; patents are for inventions (slow, costly — only with advocate advice).",
            "Every contributor (co-founder, intern, freelancer, agency) should sign IP assignment to the entity — paying someone does not automatically transfer all rights.",
            "Keep dated records: repo history, design files, search screenshots — evidence of first use helps trademark claims.",
        ]
        if req.college_project:
            ip.insert(0, "COLLEGE IP WARNING: if this is a college project, your institute's IP policy may claim rights in project work. Get a written NOC / IP waiver from the college (T&P cell / HoD) before commercialising, filing trademark in your name, or raising money.")
        privacy = []
        if req.handles_personal_data:
            privacy = [
                "DPDP Act 2023: collect only data you need, state the purpose, take clear consent, allow withdrawal/erasure requests.",
                "Publish a privacy policy naming what you collect, why, retention period, and a grievance contact.",
                "Minors' data needs verifiable guardian consent — critical for student-facing products.",
                "Secure basics: HTTPS, hashed passwords/OTP, least-privilege access, backups; report breaches per DPDP rules when notified.",
                "Do not sell/share personal data with advertisers without explicit consent.",
                "Cookie/analytics consent banner if you track users beyond essential cookies.",
            ]
        else:
            privacy = ["You said no personal data is handled — re-check: even names, phone numbers, emails or device IDs count under DPDP."]

        costs = [
            CostItem(item="Udyam (MSME) registration", estimate="Free", note="Official portal only: udyamregistration.gov.in"),
            CostItem(item="GST registration", estimate="Free (govt fee)", note="Professional help optional"),
            CostItem(item="Trademark filing (per class)", estimate="₹4,500 startup/MSME/individual · ₹9,000 others (estimate — verify current IP India fee)",
                     note="Advocate search/opinion extra; objection replies cost more"),
            CostItem(item=f"Incorporation — {recommended}", estimate=next(
                e.setup_cost_estimate for e in entities if e.name == recommended),
                note="Estimate only; MCA fees vary by authorised capital/state stamp duty"),
            CostItem(item="Advocate/CA first consultation", estimate="₹2,000–₹10,000 (estimate)",
                     note="Worth it before incorporation, trademark filing, or signing anything"),
            CostItem(item="Annual compliance (CA + filings)", estimate="₹10,000–₹60,000/yr (estimate, entity-dependent)",
                     note="Proprietorship lowest; Pvt Ltd highest"),
        ]

        risks = [
            "Operating as proprietorship/partnership leaves personal assets exposed to business liability.",
            "Branding before trademark search can force a costly rename after an objection or opposition.",
            "No founders' agreement / IP assignment is the commonest student-startup dispute.",
            "Missing MCA/GST deadlines creates daily late fees even with zero revenue.",
        ]
        if flags["food"]:
            risks.append("Selling food without FSSAI licence risks closure and penalties — licence before first sale.")
        if flags["fintech"]:
            risks.append("Fintech without RBI-regulated partner/licence can be shut down; never hold customer funds informally.")
        if flags["health"]:
            risks.append("Health claims/services without licences risk regulatory action — avoid diagnosis/treatment claims without approval.")
        if flags["marketplace"]:
            risks.append("Marketplaces carry consumer-protection duties (grievance officer, seller disclosures, refund timelines).")
        if req.college_project:
            risks.append("College IP policy may claim project ownership — written NOC before commercial use.")

        next_actions = [
            "Run the free IP India trademark search for the name in the classes listed; save dated screenshots.",
            "Reserve domain + social handles today (cheap, reversible).",
            "Decide entity with the comparison above; get founder approval in writing before any filing.",
            "Sign founders' agreement + IP assignments (and college NOC if applicable).",
            "Book one advocate/CA consultation before incorporating or filing the trademark.",
            "Put compliance dates (ITR/GST/MCA) in a calendar with 15-day early reminders.",
        ]

        unknowns = ["Official trademark search not run yet — name clearance is unknown until IP India search + counsel review.","Founder-specific facts (existing registrations, contracts, revenue) not verified — checklist must be confirmed on official portals."]
        if not req.sector:
            unknowns.append("Sector unstated — sector licences (FSSAI, RBI, health) cannot be ruled in/out.")
        if not req.revenue_model:
            unknowns.append("Revenue model unstated — GST threshold and payment-gateway requirements unclear.")
        if not req.team:
            unknowns.append("Team composition unstated — founders' agreement and IP assignment scope unclear.")
        if req.stage.lower() in ("idea", "idea / prototype"):
            unknowns.append("Pre-revenue stage: incorporation timing is a judgement call — free steps first, paid filings when traction/fundraising is real.")

        filled = sum(bool(x) for x in (req.pitch, req.problem, req.solution, req.customer,
                                       req.sector, req.revenue_model, req.team))
        confidence = round(min(0.4 + 0.06 * filled, 0.8), 2)

        source = "deterministic"
        if self._llm:
            try:
                res = await self._llm.generate_json(
                    system_prompt=("You are Ananya, legal-information cofounder for Indian startups. "
                                   "Information only, never legal advice or representation. Never invent "
                                   "laws, fees, or deadlines. Return JSON: recommendation (string), "
                                   "extra_next_actions (list[str])."),
                    user_prompt=f"Idea: {name}. Pitch: {req.pitch}. Sector: {req.sector}. "
                                f"Stage: {req.stage}. Founders: {req.founders}. "
                                f"Recommended entity (deterministic): {recommended}.")
                if res.status == "live" and res.content:
                    if isinstance(res.content.get("recommendation"), str) and res.content["recommendation"].strip():
                        recommendation = res.content["recommendation"].strip()
                    extra = [str(x) for x in res.content.get("extra_next_actions", []) if str(x).strip()]
                    next_actions = (next_actions + extra)[:8]
                    source = "llm+deterministic"
            except Exception:
                pass  # deterministic checklist stands; never fake LLM output

        return LegalReport(
            idea_name=name, focus=req.focus.value, source=source, provenance=provenance(source, req, confidence=confidence if "confidence" in locals() else None), confidence=confidence,
            disclaimer=DISCLAIMER, recommendation=recommendation,
            entity_options=entities, recommended_entity=recommended,
            registration_checklist=checklist, trademark=trademark,
            compliance_calendar=calendar, contracts=contracts, ip_ownership=ip,
            privacy_checklist=privacy, costs=costs, risks=risks,
            next_actions=next_actions, unknowns=unknowns)
