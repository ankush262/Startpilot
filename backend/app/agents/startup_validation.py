from typing import Any
from uuid import uuid4

from app.agents.base import BaseSpecialistAgent, RunContext
from app.integrations.llm_provider import LLMProvider
from app.schemas.evidence import ClaimCategory
from app.schemas.research_intelligence import ResearchIntelligenceReport
from app.schemas.social_intelligence import SentimentLabel, SocialIntelligenceReport
from app.schemas.startup_validation import (
    BusinessModelCanvas,
    CanvasSection,
    ClarifyingQuestion,
    CustomerPersona,
    FounderRecommendation,
    IdeaValidationSummary,
    LeanCanvas,
    ProblemSolutionFitAssessment,
    ProductMarketFitScore,
    ScoreCriterion,
    StartupStage,
    StartupValidationReport,
    StartupValidationRequest,
    ValidationCapability,
    ValidationExperiment,
)
from app.tools.base import ProviderFetchResult


class StartupValidationAgent(
    BaseSpecialistAgent[StartupValidationRequest, StartupValidationReport]
):
    """Specialist agent delivering the 7 Startup Validation capabilities from the PRD."""

    agent_name = "startup_validation"

    def __init__(self, llm_provider: LLMProvider | None = None) -> None:
        self._llm = llm_provider

    async def run(
        self, request: StartupValidationRequest
    ) -> StartupValidationReport:
        """Execute selected Startup Validation capabilities with full evidence traceability."""
        ctx = RunContext(self.agent_name, jurisdiction=request.geography)
        requested = set(request.capabilities)

        research_cids, social_cids = self._ingest_upstream_evidence(
            request.research_report, request.social_report, ctx
        )
        all_cids = [*research_cids, *social_cids]

        clarifying_questions = self._build_clarifying_questions(request)
        for q in clarifying_questions:
            ctx.add_unknown(
                topic=f"clarification:{q.field}",
                question=q.question,
                impact=q.priority,
                suggested_experiment=q.why_it_matters,
            )

        llm_enrichment = await self._maybe_enrich_with_llm(request, ctx)

        psf = (
            self._assess_problem_solution_fit(request, research_cids, social_cids, ctx)
            if ValidationCapability.PROBLEM_SOLUTION_FIT in requested
            or ValidationCapability.AI_IDEA_VALIDATION in requested
            or ValidationCapability.PRODUCT_MARKET_FIT_SCORE in requested
            else None
        )
        pmf_score = (
            self._compute_pmf_score(request, psf, research_cids, social_cids, ctx)
            if ValidationCapability.PRODUCT_MARKET_FIT_SCORE in requested
            or ValidationCapability.AI_IDEA_VALIDATION in requested
            else None
        )
        idea_validation = (
            self._build_idea_validation(
                request, clarifying_questions, psf, pmf_score, all_cids, llm_enrichment, ctx
            )
            if ValidationCapability.AI_IDEA_VALIDATION in requested
            else None
        )
        lean_canvas = (
            self._build_lean_canvas(request, research_cids, social_cids)
            if ValidationCapability.LEAN_CANVAS in requested
            else None
        )
        bmc = (
            self._build_business_model_canvas(request, research_cids, social_cids)
            if ValidationCapability.BUSINESS_MODEL_CANVAS in requested
            else None
        )
        personas = (
            self._build_customer_personas(request, research_cids, social_cids)
            if ValidationCapability.CUSTOMER_PERSONAS in requested
            else []
        )
        recommendations = (
            self._build_recommendations(
                request, clarifying_questions, psf, pmf_score, llm_enrichment
            )
            if ValidationCapability.AI_FEEDBACK_RECOMMENDATIONS in requested
            else []
        )

        assessment_id = request.assessment_id or f"val_{uuid4().hex[:10]}"

        return StartupValidationReport(
            project_id=request.project_id,
            assessment_id=assessment_id,
            previous_assessment_id=request.previous_assessment_id,
            revision=request.revision,
            startup_idea=request.startup_idea,
            idea_validation=idea_validation,
            lean_canvas=lean_canvas,
            business_model_canvas=bmc,
            customer_personas=personas,
            problem_solution_fit=(
                psf if ValidationCapability.PROBLEM_SOLUTION_FIT in requested else None
            ),
            product_market_fit_score=(
                pmf_score
                if ValidationCapability.PRODUCT_MARKET_FIT_SCORE in requested
                else None
            ),
            recommendations=recommendations,
            citations=ctx.citations.all(),
            evidence_items=ctx.evidence,
            conflicts=ctx.conflicts,
            unknowns=ctx.unknowns,
            metadata=ctx.build_metadata([c.value for c in request.capabilities]),
        )

    def _ingest_upstream_evidence(
        self,
        research: ResearchIntelligenceReport | None,
        social: SocialIntelligenceReport | None,
        ctx: RunContext,
    ) -> tuple[list[str], list[str]]:
        """Import citations, conflicts, and unknowns from Agents 1 & 2 into this run."""
        research_cids: list[str] = []
        social_cids: list[str] = []

        if research:
            for cit in research.citations:
                cid = ctx.citations.register(
                    title=cit.title,
                    url=cit.url,
                    source_type=cit.source_type,
                    publisher=cit.publisher,
                    author=cit.author,
                    published_at=cit.published_at,
                    jurisdiction=cit.jurisdiction,
                    snippet=cit.snippet,
                    confidence=cit.confidence,
                )
                research_cids.append(cid)
            for conflict in research.conflicts:
                ctx.conflicts.append(conflict)
            for gap in research.unknowns[:5]:
                ctx.add_unknown(
                    topic=gap.topic,
                    question=gap.question,
                    impact=gap.impact,
                    suggested_experiment=gap.suggested_experiment,
                )
        else:
            ctx.add_unknown(
                topic="market_research",
                question="No Research & Market Intelligence report attached; market and competitor claims are unverified.",
                impact="high",
                suggested_experiment="Run Research & Market Intelligence agent before finalizing validation decisions.",
            )

        if social:
            for cit in social.citations:
                cid = ctx.citations.register(
                    title=cit.title,
                    url=cit.url,
                    source_type=cit.source_type,
                    publisher=cit.publisher,
                    author=cit.author,
                    published_at=cit.published_at,
                    jurisdiction=cit.jurisdiction,
                    snippet=cit.snippet,
                    confidence=cit.confidence,
                )
                social_cids.append(cid)
            for conflict in social.conflicts:
                ctx.conflicts.append(conflict)
        else:
            ctx.add_unknown(
                topic="social_intelligence",
                question="No Social Intelligence report attached; community sentiment and launch chatter are unverified.",
                impact="medium",
                suggested_experiment="Run Social Intelligence agent across Reddit, Hacker News, and Product Hunt.",
            )

        return research_cids, social_cids

    async def _maybe_enrich_with_llm(
        self, request: StartupValidationRequest, ctx: RunContext
    ) -> dict[str, Any] | None:
        if not self._llm:
            ctx.record_provider(
                ProviderFetchResult(
                    provider_name="llm",
                    status="unconfigured",
                    warnings=["No LLM provider configured; running deterministic validation synthesis."],
                )
            )
            return None

        system_prompt = (
            "You are an evidence-disciplined startup validation advisor. "
            "Never invent traction, customer counts, revenue, or citations. "
            "Return JSON with optional keys: executive_summary (string), extra_risks (list[str]), "
            "extra_recommendations (list[dict(title, action, rationale)])."
        )
        user_prompt = (
            f"Idea: {request.startup_idea}\n"
            f"Problem: {request.problem_statement or 'unspecified'}\n"
            f"Solution: {request.proposed_solution or 'unspecified'}\n"
            f"Customer: {request.target_customer or 'unspecified'}\n"
            f"Geography: {request.geography}\n"
            f"Stage: {request.stage.value}\n"
            f"Research attached: {bool(request.research_report)}\n"
            f"Social attached: {bool(request.social_report)}"
        )
        res = await self._llm.generate_json(
            system_prompt=system_prompt, user_prompt=user_prompt
        )
        ctx.record_provider(
            ProviderFetchResult(
                provider_name=res.provider,
                status=res.status,
                warnings=[res.warning] if res.warning else [],
            )
        )
        return res.content if res.status == "live" else None

    @staticmethod
    def _build_clarifying_questions(
        request: StartupValidationRequest,
    ) -> list[ClarifyingQuestion]:
        questions: list[ClarifyingQuestion] = []
        if not request.problem_statement:
            questions.append(
                ClarifyingQuestion(
                    field="problem_statement",
                    question="What specific, costly problem does the target user experience today?",
                    why_it_matters="Problem-solution fit cannot be evaluated without a concrete pain definition.",
                    priority="high",
                )
            )
        if not request.target_customer:
            questions.append(
                ClarifyingQuestion(
                    field="target_customer",
                    question="Who is the exact initial Ideal Customer Profile (role, industry, company size)?",
                    why_it_matters="Personas, channels, and pricing depend on a narrow initial buyer segment.",
                    priority="high",
                )
            )
        if not request.proposed_solution:
            questions.append(
                ClarifyingQuestion(
                    field="proposed_solution",
                    question="What is the minimum core workflow or product capability you plan to deliver first?",
                    why_it_matters="Required to distinguish must-have MVP value from broad vision.",
                    priority="medium",
                )
            )
        if not request.revenue_model_hypothesis or not request.pricing_hypothesis_usd:
            questions.append(
                ClarifyingQuestion(
                    field="pricing_and_revenue",
                    question="How will you charge (subscription, usage, transaction) and at what target price point?",
                    why_it_matters="Validates commercial viability and willingness-to-pay assumptions.",
                    priority="medium",
                )
            )
        if request.traction.customer_interviews_count == 0:
            questions.append(
                ClarifyingQuestion(
                    field="customer_interviews",
                    question="Have you interviewed target buyers about their current workarounds and budget?",
                    why_it_matters="Direct interviews separate founder assumptions from observed buyer behavior.",
                    priority="high",
                )
            )
        return questions

    def _assess_problem_solution_fit(
        self,
        request: StartupValidationRequest,
        research_cids: list[str],
        social_cids: list[str],
        ctx: RunContext,
    ) -> ProblemSolutionFitAssessment:
        pain_points: list[str] = []
        if request.research_report:
            pain_points.extend(
                p.pain_point[:150]
                for p in request.research_report.customer_pain_points[:4]
            )
        if request.social_report:
            for post in [
                *request.social_report.reddit_discussions,
                *request.social_report.hacker_news_discussions,
            ]:
                if post.sentiment == SentimentLabel.NEGATIVE and len(pain_points) < 6:
                    pain_points.append(
                        f"[{post.platform.value}] {post.title or post.content_excerpt[:120]}"
                    )

        score = 20.0
        if request.problem_statement:
            score += 20.0
        if request.proposed_solution:
            score += 20.0
        if request.target_customer:
            score += 10.0
        if pain_points:
            score += min(20.0, len(pain_points) * 5.0)
        if request.traction.customer_interviews_count >= 5:
            score += 10.0
        score = min(100.0, round(score, 1))

        if score >= 75:
            fit_level = "strong"
        elif score >= 50:
            fit_level = "emerging"
        elif score >= 30:
            fit_level = "weak"
        else:
            fit_level = "unverified"

        unaddressed_gaps: list[str] = []
        if not pain_points:
            unaddressed_gaps.append("No external customer pain-point evidence linked yet.")
        if not request.proposed_solution:
            unaddressed_gaps.append("Proposed solution workflow not yet specified.")
        if request.traction.customer_interviews_count < 5:
            unaddressed_gaps.append(
                f"Only {request.traction.customer_interviews_count} customer interview(s) recorded (target >= 5)."
            )

        cids = [*research_cids[:4], *social_cids[:4]]
        ctx.add_evidence(
            statement=f"Problem-Solution Fit assessed at {score}/100 ({fit_level}).",
            category=(
                ClaimCategory.FACT if pain_points and request.traction.customer_interviews_count >= 5
                else ClaimCategory.HYPOTHESIS
            ),
            confidence=0.75 if pain_points else 0.45,
            citation_ids=cids,
        )

        return ProblemSolutionFitAssessment(
            fit_score=score,
            fit_level=fit_level,
            core_problem=request.problem_statement
            or f"Problem implied by idea: {request.startup_idea}",
            proposed_value_proposition=request.proposed_solution
            or f"Value proposition hypothesis for {request.startup_idea}",
            addressed_pain_points=pain_points,
            unaddressed_gaps=unaddressed_gaps,
            rationale=(
                f"Derived from problem/solution clarity, {len(pain_points)} observed pain signal(s), "
                f"and {request.traction.customer_interviews_count} customer interview(s)."
            ),
            citation_ids=cids,
        )

    def _compute_pmf_score(
        self,
        request: StartupValidationRequest,
        psf: ProblemSolutionFitAssessment | None,
        research_cids: list[str],
        social_cids: list[str],
        ctx: RunContext,
    ) -> ProductMarketFitScore:
        """Transparent weighted 0-100 score; never fabricates traction (FR-016)."""
        res = request.research_report
        soc = request.social_report
        tr = request.traction

        # 1. Problem & Market Evidence (0.25)
        market_pts = 20.0
        if res:
            if res.customer_pain_points:
                market_pts += 25.0
            if res.market_trends:
                market_pts += 20.0
            if res.tam_sam_som and res.tam_sam_som.tam.value_usd:
                market_pts += 20.0
            if res.research_papers or res.industry_reports:
                market_pts += 15.0
        market_pts = min(100.0, market_pts)

        # 2. Competitive Differentiation (0.20)
        comp_pts = 25.0
        if res and res.competitor_analysis:
            comp_pts += 30.0
        if res and res.gap_analysis:
            comp_pts += 25.0
        if request.unfair_advantage_hypothesis:
            comp_pts += 20.0
        comp_pts = min(100.0, comp_pts)

        # 3. Customer Discovery Traction (0.20)
        disc_pts = min(100.0, tr.customer_interviews_count * 7.0 + tr.waitlist_or_loi_count * 2.5)
        if soc and soc.community_sentiment and soc.community_sentiment.total_items_analyzed > 0:
            disc_pts = min(100.0, disc_pts + 15.0)

        # 4. Solution & Monetization Clarity (0.15)
        sol_pts = psf.fit_score * 0.6 if psf else 20.0
        if request.revenue_model_hypothesis:
            sol_pts += 20.0
        if request.pricing_hypothesis_usd:
            sol_pts += 20.0
        sol_pts = min(100.0, round(sol_pts, 1))

        # 5. Early Adoption / Retention Signal (0.20)
        adopt_pts = min(100.0, tr.active_pilot_users * 4.0 + tr.paying_customers * 15.0)
        if tr.monthly_retention_pct is not None:
            adopt_pts = min(100.0, adopt_pts + tr.monthly_retention_pct * 0.4)
        if request.stage == StartupStage.IDEA and adopt_pts == 0:
            adopt_pts = 10.0

        raw_criteria = [
            (
                "Problem & Market Evidence",
                0.25,
                market_pts,
                f"{len(research_cids)} research citation(s) attached.",
                "Low if live web/report research has not been run yet.",
            ),
            (
                "Competitive Differentiation",
                0.20,
                comp_pts,
                f"{len(res.competitor_analysis) if res else 0} competitor(s) analyzed.",
                "Requires buyer feedback to verify differentiation claims.",
            ),
            (
                "Customer Discovery & Social Signal",
                0.20,
                round(disc_pts, 1),
                f"{tr.customer_interviews_count} interviews, {tr.waitlist_or_loi_count} waitlist/LOIs, {len(social_cids)} social citations.",
                "Social chatter does not replace direct willingness-to-pay interviews.",
            ),
            (
                "Solution & Monetization Clarity",
                0.15,
                sol_pts,
                "Problem/solution fit plus pricing and revenue model clarity.",
                "Pricing hypothesis remains unvalidated until buyers pay.",
            ),
            (
                "Early Adoption & Retention Signal",
                0.20,
                round(adopt_pts, 1),
                f"{tr.active_pilot_users} pilot users, {tr.paying_customers} paying customers.",
                "Pre-revenue ideas naturally score low here until an MVP pilot runs.",
            ),
        ]

        criteria: list[ScoreCriterion] = []
        total_score = 0.0
        for name, weight, score, basis, limitation in raw_criteria:
            contrib = round(score * weight, 2)
            total_score += contrib
            criteria.append(
                ScoreCriterion(
                    name=name,
                    weight=weight,
                    score=round(score, 1),
                    weighted_contribution=contrib,
                    evidence_basis=basis,
                    limitation=limitation,
                )
            )

        total_score = round(min(100.0, total_score), 1)
        if total_score >= 75:
            band = "strong_pmf"
        elif total_score >= 58:
            band = "early_pmf"
        elif total_score >= 42:
            band = "solution_validation"
        elif total_score >= 25:
            band = "problem_discovery"
        else:
            band = "pre_validation"

        ctx.add_evidence(
            statement=f"Explainable PMF/Validation readiness score = {total_score}/100 ({band}).",
            category=ClaimCategory.HYPOTHESIS,
            confidence=0.7,
            citation_ids=[*research_cids[:3], *social_cids[:3]],
            notes="Weighted heuristic score; not a guarantee of startup success (FR-016).",
        )

        return ProductMarketFitScore(
            overall_score=total_score,
            readiness_band=band,
            criteria=criteria,
            is_guarantee=False,
        )

    def _build_idea_validation(
        self,
        request: StartupValidationRequest,
        clarifying_questions: list[ClarifyingQuestion],
        psf: ProblemSolutionFitAssessment | None,
        pmf_score: ProductMarketFitScore | None,
        all_cids: list[str],
        llm_enrichment: dict[str, Any] | None,
        ctx: RunContext,
    ) -> IdeaValidationSummary:
        score = pmf_score.overall_score if pmf_score else 0.0
        if score >= 65 and request.traction.paying_customers > 0:
            verdict = "strong_evidence"
        elif score >= 45:
            verdict = "promising_needs_validation"
        elif clarifying_questions:
            verdict = "early_hypothesis"
        else:
            verdict = "high_risk"

        strengths: list[str] = []
        if request.problem_statement:
            strengths.append(f"Clear problem framing: {request.problem_statement[:140]}")
        if request.research_report and request.research_report.opportunities:
            strengths.append(
                f"{len(request.research_report.opportunities)} market opportunity signal(s) identified."
            )
        if request.traction.customer_interviews_count > 0:
            strengths.append(
                f"Founder-led discovery underway ({request.traction.customer_interviews_count} interviews)."
            )
        if not strengths:
            strengths.append("Early-stage concept ready for structured customer discovery.")

        risks: list[str] = [
            gap.question for gap in ctx.unknowns[:4]
        ]
        if psf and psf.unaddressed_gaps:
            risks.extend(psf.unaddressed_gaps[:2])
        if llm_enrichment and isinstance(llm_enrichment.get("extra_risks"), list):
            risks.extend(str(r) for r in llm_enrichment["extra_risks"][:3])

        verified_facts = [
            f"Stage={request.stage.value}, Geography={request.geography}",
            *(
                [f"Imported {len(all_cids)} external research/social citation(s)."]
                if all_cids
                else []
            ),
        ]
        assumptions = [
            *(
                [f"Target customer ICP: {request.target_customer}"]
                if request.target_customer
                else ["Target customer segment still unvalidated."]
            ),
            *(
                [f"Revenue model hypothesis: {request.revenue_model_hypothesis}"]
                if request.revenue_model_hypothesis
                else ["Monetization and pricing willingness remain unvalidated assumptions."]
            ),
        ]
        hypotheses = [
            f"If {request.target_customer or 'target buyers'} adopt {request.proposed_solution or request.startup_idea}, "
            "they will experience measurable reduction in their core workflow bottleneck."
        ]

        summary = (
            str(llm_enrichment["executive_summary"])
            if llm_enrichment and llm_enrichment.get("executive_summary")
            else (
                f"Validation status for '{request.startup_idea}': {verdict} "
                f"(readiness score {score}/100 across {len(all_cids)} linked citation(s) "
                f"and {len(ctx.unknowns)} open unknown(s))."
            )
        )

        return IdeaValidationSummary(
            verdict=verdict,
            executive_summary=summary,
            strengths=strengths,
            key_risks=list(dict.fromkeys(risks)),
            clarifying_questions=clarifying_questions,
            verified_facts=verified_facts,
            key_assumptions=assumptions,
            testable_hypotheses=hypotheses,
            critical_unknowns=[u.question for u in ctx.unknowns],
        )

    def _build_lean_canvas(
        self,
        request: StartupValidationRequest,
        research_cids: list[str],
        social_cids: list[str],
    ) -> LeanCanvas:
        res = request.research_report
        pains = (
            [p.pain_point[:140] for p in res.customer_pain_points[:3]]
            if res and res.customer_pain_points
            else ([request.problem_statement] if request.problem_statement else ["Unverified customer problem"])
        )
        alternatives = (
            [s.name for s in res.existing_solutions[:3]]
            if res and res.existing_solutions
            else ["Manual workarounds / spreadsheets / incumbent point tools"]
        )
        channels = self._infer_channels(request)

        return LeanCanvas(
            problem=CanvasSection(
                items=[*pains, f"Existing alternatives: {', '.join(alternatives)}"],
                status="partial_evidence" if res and res.customer_pain_points else "hypothesis",
                citation_ids=research_cids[:3],
            ),
            solution=CanvasSection(
                items=[request.proposed_solution or request.startup_idea],
                status="hypothesis",
            ),
            key_metrics=CanvasSection(
                items=[
                    "Activation rate from discovery to core workflow",
                    "Weekly active usage / retention",
                    "Paid conversion from pilot users",
                ],
                status="hypothesis",
            ),
            unique_value_proposition=CanvasSection(
                items=[
                    f"For {request.target_customer or 'early-stage buyers'}: {request.startup_idea}"
                ],
                status="hypothesis",
            ),
            unfair_advantage=CanvasSection(
                items=[
                    request.unfair_advantage_hypothesis
                    or "To be validated (proprietary workflow data, distribution, or domain expertise)."
                ],
                status="hypothesis" if request.unfair_advantage_hypothesis else "unknown",
            ),
            channels=CanvasSection(
                items=channels,
                status="partial_evidence" if social_cids else "hypothesis",
                citation_ids=social_cids[:3],
            ),
            customer_segments=CanvasSection(
                items=[
                    request.target_customer or "Initial ICP (needs narrowing)",
                    f"Geography: {request.geography}",
                ],
                status="hypothesis",
            ),
            cost_structure=CanvasSection(
                items=[
                    "Product engineering & cloud/LLM inference",
                    "Customer discovery & GTM acquisition",
                    *(request.constraints[:2]),
                ],
                status="hypothesis",
            ),
            revenue_streams=CanvasSection(
                items=[
                    request.revenue_model_hypothesis or "Subscription / usage pricing (unvalidated)",
                    *(
                        [f"Target ACV/price: ${request.pricing_hypothesis_usd:,.2f}"]
                        if request.pricing_hypothesis_usd
                        else []
                    ),
                ],
                status="hypothesis",
            ),
        )

    def _build_business_model_canvas(
        self,
        request: StartupValidationRequest,
        research_cids: list[str],
        social_cids: list[str],
    ) -> BusinessModelCanvas:
        lean = self._build_lean_canvas(request, research_cids, social_cids)
        return BusinessModelCanvas(
            key_partners=CanvasSection(
                items=[
                    "Cloud / AI model providers",
                    "Ecosystem distribution or integration partners",
                ],
                status="hypothesis",
            ),
            key_activities=CanvasSection(
                items=[
                    "Continuous customer discovery & validation",
                    "Core product development & reliability",
                    "Distribution and onboarding",
                ],
                status="hypothesis",
            ),
            key_resources=CanvasSection(
                items=[
                    "Founding team & domain knowledge",
                    "Proprietary dataset / workflow integrations",
                ],
                status="hypothesis",
            ),
            value_propositions=lean.unique_value_proposition,
            customer_relationships=CanvasSection(
                items=[
                    "High-touch founder onboarding for first 10 design partners",
                    "Self-serve product guidance after MVP validation",
                ],
                status="hypothesis",
            ),
            channels=lean.channels,
            customer_segments=lean.customer_segments,
            cost_structure=lean.cost_structure,
            revenue_streams=lean.revenue_streams,
        )

    def _build_customer_personas(
        self,
        request: StartupValidationRequest,
        research_cids: list[str],
        social_cids: list[str],
    ) -> list[CustomerPersona]:
        segment = request.target_customer or "Early-stage target buyer"
        res = request.research_report
        pains = (
            [p.pain_point[:140] for p in res.customer_pain_points[:3]]
            if res and res.customer_pain_points
            else [request.problem_statement or "Time lost to fragmented manual workflows"]
        )
        alternatives = (
            [c.name for c in res.competitor_analysis[:3]]
            if res and res.competitor_analysis
            else ["Spreadsheets & status-quo tools"]
        )
        channels = self._infer_channels(request)
        wtp = (
            f"Hypothesis: ${request.pricing_hypothesis_usd:,.2f} ({request.revenue_model_hypothesis or 'recurring'})"
            if request.pricing_hypothesis_usd
            else "Unvalidated — test pricing sensitivity in interviews."
        )
        return [
            CustomerPersona(
                persona_name=f"Primary Buyer — {segment}",
                segment=segment,
                profile_summary=(
                    f"Buyer operating in {request.geography} evaluating solutions for '{request.startup_idea}'."
                ),
                jobs_to_be_done=[
                    f"Solve: {request.problem_statement or request.startup_idea}",
                    "Reduce manual effort and avoid costly mistakes.",
                ],
                pain_points=pains,
                current_alternatives=alternatives,
                buying_triggers=[
                    "Manual process breaks under growth",
                    "Urgent deadline or competitive pressure",
                ],
                willingness_to_pay_hypothesis=wtp,
                preferred_channels=channels,
                evidence_status="partial_evidence" if research_cids or social_cids else "hypothesis",
                citation_ids=[*research_cids[:3], *social_cids[:2]],
            )
        ]

    @staticmethod
    def _build_recommendations(
        request: StartupValidationRequest,
        clarifying_questions: list[ClarifyingQuestion],
        psf: ProblemSolutionFitAssessment | None,
        pmf_score: ProductMarketFitScore | None,
        llm_enrichment: dict[str, Any] | None,
    ) -> list[FounderRecommendation]:
        recs: list[FounderRecommendation] = []

        if request.traction.customer_interviews_count < 10:
            recs.append(
                FounderRecommendation(
                    priority="P0",
                    category="customer_discovery",
                    title="Complete 10 structured problem discovery interviews",
                    action="Interview 10 target buyers about their last time experiencing the problem, current workarounds, and budget.",
                    rationale=f"Currently {request.traction.customer_interviews_count} interview(s) logged.",
                    experiment=ValidationExperiment(
                        hypothesis="Target ICP experiences this problem frequently enough to prioritize switching.",
                        experiment_design="Run 20-minute scripted problem interviews without pitching the solution first.",
                        success_metric="Share of interviewees citing the pain as a top-3 priority",
                        pass_threshold=">= 60% (6 of 10) confirm active pain and budget/workaround",
                        estimated_effort="1-2 weeks",
                    ),
                )
            )

        if not request.pricing_hypothesis_usd or request.traction.paying_customers == 0:
            recs.append(
                FounderRecommendation(
                    priority="P0",
                    category="monetization_validation",
                    title="Validate willingness to pay before building full scope",
                    action="Test a concrete offer or paid pilot / LOI with 3-5 prospective buyers.",
                    rationale="No paying-customer validation recorded yet.",
                    experiment=ValidationExperiment(
                        hypothesis="Buyers will commit budget or signed pilot intent for the core workflow.",
                        experiment_design="Present a concierge/clickable prototype and ask for a pilot deposit or LOI.",
                        success_metric="Paid pilot commitments or signed LOIs",
                        pass_threshold=">= 2 commitments out of 10 qualified prospects",
                        estimated_effort="2 weeks",
                    ),
                )
            )

        if clarifying_questions:
            recs.append(
                FounderRecommendation(
                    priority="P1",
                    category="context_completeness",
                    title="Resolve missing project validation inputs and rerun",
                    action=f"Answer {len(clarifying_questions)} open clarifying question(s) and rerun assessment.",
                    rationale="Missing inputs lower problem-solution clarity and widen assumptions.",
                )
            )

        if psf and psf.unaddressed_gaps:
            recs.append(
                FounderRecommendation(
                    priority="P1",
                    category="problem_solution_fit",
                    title="Close evidence gaps in Problem-Solution Fit",
                    action="; ".join(psf.unaddressed_gaps[:2]),
                    rationale=f"Current Problem-Solution Fit score is {psf.fit_score}/100.",
                )
            )

        if llm_enrichment and isinstance(llm_enrichment.get("extra_recommendations"), list):
            for extra in llm_enrichment["extra_recommendations"][:2]:
                if isinstance(extra, dict) and extra.get("title") and extra.get("action"):
                    recs.append(
                        FounderRecommendation(
                            priority="P2",
                            category="ai_advisor",
                            title=str(extra["title"]),
                            action=str(extra["action"]),
                            rationale=str(extra.get("rationale") or "AI synthesis recommendation"),
                        )
                    )

        return recs

    @staticmethod
    def _infer_channels(request: StartupValidationRequest) -> list[str]:
        channels: list[str] = []
        if request.social_report:
            if request.social_report.reddit_discussions:
                channels.append("Reddit niche communities")
            if request.social_report.hacker_news_discussions:
                channels.append("Hacker News / developer communities")
            if request.social_report.product_hunt_launches:
                channels.append("Product Hunt launch")
            if request.social_report.linkedin_updates:
                channels.append("LinkedIn founder outbound & content")
        if not channels:
            channels = [
                "Direct founder outreach to ICP",
                "Relevant online communities (Reddit / Hacker News / LinkedIn)",
            ]
        return channels
