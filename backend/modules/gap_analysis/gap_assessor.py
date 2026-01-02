"""
Gap Assessor Module for LOPDP Compliance Evaluation.

This module provides comprehensive gap analysis capabilities for evaluating
company compliance with Ecuador's Data Protection Law (LOPDP).

Author: Ecuador Data Guard Team
Version: 1.0.0
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Optional
import structlog

from ..core.model_selector import model_selector
from ..core.prompt_shield import prompt_shield
from .obligations import (
    ObligationCategory,
    RiskLevel,
    Obligation,
    OBLIGACIONES_LOPDP,
    get_obligation_by_id,
)


logger = structlog.get_logger(__name__)


class ComplianceStatus(Enum):
    """Compliance status for an obligation."""
    COMPLIANT = "compliant"
    PARTIAL = "partial"
    NON_COMPLIANT = "non_compliant"
    NOT_APPLICABLE = "not_applicable"
    NOT_EVALUATED = "not_evaluated"


class OverallComplianceLevel(Enum):
    """Overall compliance level for the organization."""
    EXCELLENT = "excellent"  # 90-100%
    GOOD = "good"  # 70-89%
    FAIR = "fair"  # 50-69%
    POOR = "poor"  # 25-49%
    CRITICAL = "critical"  # 0-24%


@dataclass
class ObligationEvaluation:
    """Evaluation result for a single obligation."""
    obligation_id: str
    obligation_name: str
    category: ObligationCategory
    risk_level: RiskLevel
    status: ComplianceStatus
    compliance_score: float  # 0.0 to 1.0
    evidence_provided: list[str]
    gaps_found: list[str]
    recommendations: list[str]
    deadline: Optional[datetime] = None
    penalty_amount: Optional[float] = None
    evaluated_at: datetime = field(default_factory=datetime.utcnow)
    notes: Optional[str] = None


@dataclass
class CategorySummary:
    """Summary of compliance for a category."""
    category: ObligationCategory
    total_obligations: int
    compliant_count: int
    partial_count: int
    non_compliant_count: int
    not_applicable_count: int
    category_score: float
    risk_exposure: float
    critical_gaps: list[str]


@dataclass
class GapAnalysisResult:
    """Complete gap analysis result for an organization."""
    company_id: str
    analysis_id: str
    overall_score: float
    overall_level: OverallComplianceLevel
    total_obligations: int
    evaluated_obligations: int
    compliant_count: int
    partial_count: int
    non_compliant_count: int
    not_applicable_count: int
    category_summaries: list[CategorySummary]
    obligation_evaluations: list[ObligationEvaluation]
    critical_findings: list[str]
    priority_actions: list[str]
    estimated_penalty_risk: float
    estimated_penalty_max: float
    compliance_trajectory: str
    recommendations: list[str]
    next_review_date: datetime
    analyzed_at: datetime = field(default_factory=datetime.utcnow)
    model_used: str = "llama3.3"
    analysis_version: str = "1.0.0"


class GapAssessor:
    """
    Gap Assessor for LOPDP Compliance Evaluation.
    
    This class provides comprehensive gap analysis capabilities to evaluate
    organization compliance with Ecuador's Data Protection Law (LOPDP).
    
    Attributes:
        company_id: The unique identifier of the company being evaluated.
        model: The LLM model to use for analysis.
        default_annual_revenue: Default annual revenue for penalty calculations.
    """
    
    def __init__(
        self,
        company_id: str,
        model: Optional[str] = None,
        default_annual_revenue: float = 1000000.0,
    ):
        """
        Initialize the Gap Assessor.
        
        Args:
            company_id: The unique identifier of the company.
            model: The LLM model to use (defaults to Llama 3.3).
            default_annual_revenue: Default annual revenue in USD for penalty calculations.
        """
        self.company_id = company_id
        self.model = model or "llama3.3"
        self.default_annual_revenue = default_annual_revenue
        self._evaluation_cache: dict[str, ObligationEvaluation] = {}
        
        logger.info(
            "GapAssessor initialized",
            company_id=company_id,
            model=self.model,
        )
    
    async def evaluate_company(
        self,
        company_data: dict,
        obligations_to_evaluate: Optional[list[str]] = None,
        include_recommendations: bool = True,
    ) -> GapAnalysisResult:
        """
        Perform a complete gap analysis for a company.
        
        This method evaluates the company's compliance across all applicable
        LOPDP obligations and generates a comprehensive report.
        
        Args:
            company_data: Dictionary containing company information.
            obligations_to_evaluate: List of obligation IDs to evaluate (None = all).
            include_recommendations: Whether to include AI-generated recommendations.
            
        Returns:
            GapAnalysisResult containing complete analysis results.
        """
        logger.info(
            "Starting company gap evaluation",
            company_id=self.company_id,
            obligations_count=len(obligations_to_evaluate) if obligations_to_evaluate else "all",
        )
        
        # Sanitize company data to protect PII
        sanitized_data = prompt_shield.sanitize(company_data)
        
        # Determine which obligations to evaluate
        if obligations_to_evaluate is None:
            obligations_to_evaluate = list(OBLIGACIONES_LOPDP.keys())
        
        # Evaluate each obligation
        evaluations: list[ObligationEvaluation] = []
        for obligation_id in obligations_to_evaluate:
            obligation = get_obligation_by_id(obligation_id)
            if obligation:
                evaluation = await self._evaluate_obligation(
                    obligation=obligation,
                    company_data=sanitized_data,
                    include_recommendations=include_recommendations,
                )
                evaluations.append(evaluation)
        
        # Calculate summary statistics
        total = len(evaluations)
        compliant = sum(1 for e in evaluations if e.status == ComplianceStatus.COMPLIANT)
        partial = sum(1 for e in evaluations if e.status == ComplianceStatus.PARTIAL)
        non_compliant = sum(1 for e in evaluations if e.status == ComplianceStatus.NON_COMPLIANT)
        not_applicable = sum(1 for e in evaluations if e.status == ComplianceStatus.NOT_APPLICABLE)
        
        # Calculate overall score
        applicable_evaluations = [e for e in evaluations if e.status != ComplianceStatus.NOT_APPLICABLE]
        if applicable_evaluations:
            overall_score = sum(e.compliance_score for e in applicable_evaluations) / len(applicable_evaluations)
        else:
            overall_score = 1.0  # No applicable obligations
        
        # Determine overall compliance level
        overall_level = self._calculate_overall_level(overall_score)
        
        # Calculate category summaries
        category_summaries = self._calculate_category_summaries(evaluations)
        
        # Identify critical findings
        critical_findings = self._identify_critical_findings(evaluations)
        
        # Generate priority actions
        priority_actions = self._generate_priority_actions(evaluations, include_recommendations)
        
        # Calculate penalty risk
        penalty_risk, penalty_max = self._calculate_penalty_risk(evaluations)
        
        # Generate overall recommendations
        recommendations = await self._generate_overall_recommendations(
            evaluations=evaluations,
            overall_score=overall_score,
            company_data=sanitized_data,
        )
        
        # Determine compliance trajectory
        compliance_trajectory = self._assess_compliance_trajectory(
            evaluations=evaluations,
            overall_score=overall_score,
        )
        
        # Calculate next review date (3 months for critical, 6 months for good)
        if overall_level in [OverallComplianceLevel.CRITICAL, OverallComplianceLevel.POOR]:
            next_review = datetime.utcnow() + timedelta(days=90)
        elif overall_level == OverallComplianceLevel.FAIR:
            next_review = datetime.utcnow() + timedelta(days=180)
        else:
            next_review = datetime.utcnow() + timedelta(days=365)
        
        result = GapAnalysisResult(
            company_id=self.company_id,
            analysis_id=f"GA-{self.company_id}-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
            overall_score=overall_score,
            overall_level=overall_level,
            total_obligations=total,
            evaluated_obligations=len(applicable_evaluations),
            compliant_count=compliant,
            partial_count=partial,
            non_compliant_count=non_compliant,
            not_applicable_count=not_applicable,
            category_summaries=category_summaries,
            obligation_evaluations=evaluations,
            critical_findings=critical_findings,
            priority_actions=priority_actions,
            estimated_penalty_risk=penalty_risk,
            estimated_penalty_max=penalty_max,
            compliance_trajectory=compliance_trajectory,
            recommendations=recommendations,
            next_review_date=next_review,
            model_used=self.model,
        )
        
        logger.info(
            "Company gap evaluation completed",
            company_id=self.company_id,
            overall_score=overall_score,
            overall_level=overall_level.value,
            non_compliant_count=non_compliant,
        )
        
        return result
    
    async def _evaluate_obligation(
        self,
        obligation: Obligation,
        company_data: dict,
        include_recommendations: bool = True,
    ) -> ObligationEvaluation:
        """
        Evaluate a single obligation for the company.
        
        Args:
            obligation: The obligation to evaluate.
            company_data: Sanitized company information.
            include_recommendations: Whether to generate recommendations.
            
        Returns:
            ObligationEvaluation with the assessment results.
        """
        # Check if obligation is applicable to this company
        is_applicable = self._check_applicability(obligation, company_data)
        
        if not is_applicable:
            return ObligationEvaluation(
                obligation_id=obligation.obligation_id,
                obligation_name=obligation.descripcion,
                category=obligation.categoria,
                risk_level=obligation.riesgo,
                status=ComplianceStatus.NOT_APPLICABLE,
                compliance_score=1.0,
                evidence_provided=[],
                gaps_found=[],
                recommendations=[],
                notes="Obligation not applicable to this company type",
            )
        
        # Collect evidence from company data
        evidence = self._collect_evidence(obligation, company_data)
        
        # Evaluate compliance status
        status, score = self._assess_compliance(obligation, evidence, company_data)
        
        # Identify gaps
        gaps = self._identify_gaps(obligation, evidence, company_data)
        
        # Generate recommendations
        recommendations: list[str] = []
        if include_recommendations and status in [ComplianceStatus.PARTIAL, ComplianceStatus.NON_COMPLIANT]:
            recommendations = await self._generate_recommendations(
                obligation=obligation,
                gaps=gaps,
                company_data=company_data,
            )
        
        # Calculate potential penalty
        penalty = self._calculate_obligation_penalty(obligation, score)
        
        # Calculate deadline if applicable
        deadline = None
        if obligation.plazo_dias:
            deadline = datetime.utcnow() + timedelta(days=obligation.plazo_dias)
        
        return ObligationEvaluation(
            obligation_id=obligation.obligation_id,
            obligation_name=obligation.descripcion,
            category=obligation.categoria,
            risk_level=obligation.riesgo,
            status=status,
            compliance_score=score,
            evidence_provided=evidence,
            gaps_found=gaps,
            recommendations=recommendations,
            deadline=deadline,
            penalty_amount=penalty,
        )
    
    def _check_applicability(self, obligation: Obligation, company_data: dict) -> bool:
        """
        Check if an obligation is applicable to the company.
        
        Args:
            obligation: The obligation to check.
            company_data: Company information.
            
        Returns:
            True if the obligation is applicable.
        """
        # Check based on company size (usingpeso_riesgo as a proxy for threshold)
        employee_count = company_data.get("employee_count", 0)
        data_subjects_count = company_data.get("data_subjects_count", 0)
        
        # Obligations with peso_riesgo > 0.85 are critical for all companies
        # Obligations with lower weight might have specific applicability criteria
        if obligation.peso_riesgo >= 0.85:
            return True
        
        # For lower risk obligations, check company-specific criteria
        # This is a simplified check - in production, more complex logic would be needed
        if data_subjects_count > 1000 or employee_count > 50:
            return True
        
        return True  # Default to applicable if no specific exclusion criteria
    
    def _collect_evidence(self, obligation: Obligation, company_data: dict) -> list[str]:
        """
        Collect evidence of compliance from company data.
        
        Args:
            obligation: The obligation being evaluated.
            company_data: Company information.
            
        Returns:
            List of evidence items found.
        """
        evidence: list[str] = []
        
        # Map obligation requirements to company data fields
        evidence_mapping = {
            "dpd_registered": "dpd_registered",
            "rat_completed": "rat_completed",
            "privacy_policy_exists": "privacy_policy_exists",
            "consent_mechanism_exists": "consent_mechanism_exists",
            "security_measures_exists": "security_measures_exists",
            "data_encryption_enabled": "data_encryption_enabled",
            "breach_notification_procedure": "breach_notification_procedure",
            "dpia_completed": "dpia_completed",
            "cookie_consent_banner": "cookie_consent_banner",
            "minor_consent_verification": "minor_consent_verification",
            "data_portability_process": "data_portability_process",
            "arco_process_implemented": "arco_process_implemented",
            "international_transfer_agreements": "international_transfer_agreements",
        }
        
        # Check for required evidence based on obligation's evidencias_requeridas
        for req in obligation.evidencias_requeridas:
            # Try to find matching field in company data
            req_lower = req.lower()
            for field_key, data_key in evidence_mapping.items():
                if field_key in req_lower or data_key in company_data:
                    value = company_data.get(data_key, False)
                    if value:
                        evidence.append(f"{data_key}: {value}")
                        break
        
        # Check for documentation
        documentation = company_data.get("documentation", {})
        if isinstance(documentation, dict):
            for doc_type in obligation.evidencias_requeridas:
                if documentation.get(doc_type, False):
                    evidence.append(f"Documentation: {doc_type}")
        
        # Check for policies
        policies = company_data.get("policies", [])
        if isinstance(policies, list):
            for policy in obligation.evidencias_requeridas:
                if policy.lower() in [p.lower() for p in policies]:
                    evidence.append(f"Policy: {policy}")
        
        return evidence
    
    def _assess_compliance(
        self,
        obligation: Obligation,
        evidence: list[str],
        company_data: dict,
    ) -> tuple[ComplianceStatus, float]:
        """
        Assess the compliance status for an obligation.
        
        Args:
            obligation: The obligation being evaluated.
            evidence: Evidence collected from company data.
            company_data: Company information.
            
        Returns:
            Tuple of (ComplianceStatus, compliance_score).
        """
        # Count required evidence items
        required_count = len(obligation.evidencias_requeridas)
        evidence_count = len(evidence)
        
        if required_count == 0:
            # No specific evidence required, check general compliance indicators
            score = company_data.get("general_compliance_score", 0.5)
            if score >= 0.9:
                return ComplianceStatus.COMPLIANT, score
            elif score >= 0.5:
                return ComplianceStatus.PARTIAL, score
            else:
                return ComplianceStatus.NON_COMPLIANT, score
        
        # Calculate compliance percentage based on evidence
        compliance_ratio = evidence_count / required_count
        
        if compliance_ratio >= 0.9:
            return ComplianceStatus.COMPLIANT, min(1.0, compliance_ratio)
        elif compliance_ratio >= 0.5:
            return ComplianceStatus.PARTIAL, compliance_ratio
        elif compliance_ratio >= 0.25:
            return ComplianceStatus.PARTIAL, compliance_ratio
        else:
            return ComplianceStatus.NON_COMPLIANT, compliance_ratio
    
    def _identify_gaps(
        self,
        obligation: Obligation,
        evidence: list[str],
        company_data: dict,
    ) -> list[str]:
        """
        Identify compliance gaps for an obligation.
        
        Args:
            obligation: The obligation being evaluated.
            evidence: Evidence collected from company data.
            company_data: Company information.
            
        Returns:
            List of identified gaps.
        """
        gaps: list[str] = []
        
        # Check for missing evidence
        for req in obligation.evidencias_requeridas:
            req_found = any(req in e for e in evidence)
            if not req_found:
                gap_description = self._get_gap_description(req)
                if gap_description:
                    gaps.append(gap_description)
                else:
                    gaps.append(f"Falta evidencia: {req}")
        
        # Check for missing documentation
        documentation = company_data.get("documentation", {})
        if isinstance(documentation, dict):
            for doc_type in obligation.evidencias_requeridas:
                if not documentation.get(doc_type, False):
                    # Check if this looks like a document type
                    if "certificado" in doc_type.lower() or "documento" in doc_type.lower():
                        gaps.append(f"Falta documentación: {doc_type}")
        
        return gaps
    
    def _get_gap_description(self, requirement: str) -> Optional[str]:
        """
        Get a human-readable description for a gap.
        
        Args:
            requirement: The requirement that is not met.
            
        Returns:
            Human-readable gap description.
        """
        requirement_lower = requirement.lower()
        
        if "dpd" in requirement_lower or "delegado" in requirement_lower:
            return "No existe Delegado de Protección de Datos (DPD) registrado ante la SPDP"
        elif "rat" in requirement_lower or "registro de actividades" in requirement_lower:
            return "El Registro de Actividades de Tratamiento (RAT) no está completo"
        elif "política" in requirement_lower or "privacidad" in requirement_lower:
            return "No existe política de privacidad actualizada"
        elif "consentimiento" in requirement_lower:
            return "No existe mecanismo de obtención de consentimiento verificable"
        elif "seguridad" in requirement_lower:
            return "No existen medidas de seguridad documentadas"
        elif "encriptación" in requirement_lower or "encriptacion" in requirement_lower:
            return "Los datos personales no están encriptados"
        elif "brecha" in requirement_lower:
            return "No existe procedimiento de notificación de brechas"
        elif "impacto" in requirement_lower or "eipd" in requirement_lower:
            return "No se ha realizado Evaluación de Impacto a la Privacidad (EIPD)"
        elif "cookie" in requirement_lower:
            return "No existe banner de consentimiento de cookies"
        elif "menor" in requirement_lower:
            return "No existe verificación de consentimiento para menores"
        elif "portabilidad" in requirement_lower:
            return "No existe proceso de portabilidad de datos"
        elif "arco" in requirement_lower:
            return "No está implementado el proceso de solicitudes ARCO-PAL"
        elif "transferencia" in requirement_lower or "internacional" in requirement_lower:
            return "Faltan acuerdos para transferencias internacionales"
        elif "certificado" in requirement_lower:
            return "Falta certificado o documentación requerida"
        
        return None
    
    async def _generate_recommendations(
        self,
        obligation: Obligation,
        gaps: list[str],
        company_data: dict,
    ) -> list[str]:
        """
        Generate AI-powered recommendations for an obligation.
        
        Args:
            obligation: The obligation with gaps.
            gaps: List of identified gaps.
            company_data: Company information.
            
        Returns:
            List of recommendations.
        """
        if not gaps:
            return []
        
        prompt = f"""
Eres un experto en cumplimiento de la Ley Orgánica de Protección de Datos Personales (LOPDP) de Ecuador.

Obligación: {obligation.descripcion}
Artículo: {obligation.articulo}
Nivel de Riesgo: {obligation.riesgo.value}
Brechas identificadas:
{chr(10).join(f"- {gap}" for gap in gaps)}

Empresa:
- Tipo: {company_data.get('company_type', 'No especificado')}
- Empleados: {company_data.get('employee_count', 0)}
- Sujetos de datos: {company_data.get('data_subjects_count', 0)}

Genera 3 recomendaciones específicas y accionables para cerrar estas brechas.
Cada recomendación debe:
1. Ser específica y medible
2. Incluir un plazo realista
3. Mencionar los artículos de la LOPDP aplicables
4. Ser apropiada para el tamaño de la empresa

Formato: Lista numerada con texto descriptivo.
"""
        
        try:
            response = await model_selector.generate(
                prompt=prompt,
                model=self.model,
                max_tokens=512,
                temperature=0.3,
            )
            
            # Parse recommendations from response
            recommendations = self._parse_recommendations(response)
            return recommendations if recommendations else self._get_default_recommendations(obligation)
        
        except Exception as e:
            logger.error(
                "Error generating recommendations",
                obligation_id=obligation.obligation_id,
                error=str(e),
            )
            return self._get_default_recommendations(obligation)
    
    def _parse_recommendations(self, response: str) -> list[str]:
        """
        Parse recommendations from LLM response.
        
        Args:
            response: Raw LLM response.
            
        Returns:
            List of parsed recommendations.
        """
        recommendations = []
        lines = response.strip().split('\n')
        
        for line in lines:
            line = line.strip()
            # Remove numbering (1., 2., -, etc.)
            cleaned = line.lstrip('0123456789.- ')
            if cleaned and len(cleaned) > 10:
                recommendations.append(cleaned)
        
        return recommendations
    
    def _get_default_recommendations(self, obligation: Obligation) -> list[str]:
        """
        Get default recommendations when AI generation fails.
        
        Args:
            obligation: The obligation with gaps.
            
        Returns:
            List of default recommendations.
        """
        return [
            f"Revisar y actualizar procesos para cumplir con {obligation.descripcion} (Art. {obligation.articulo})",
            f"Documentar evidencias de cumplimiento para {obligation.descripcion}",
            f"Establecer un plan de acción para alcanzar el cumplimiento total en un plazo de 90 días",
        ]
    
    def _calculate_obligation_penalty(
        self,
        obligation: Obligation,
        compliance_score: float,
    ) -> Optional[float]:
        """
        Calculate potential penalty for non-compliance.
        
        Args:
            obligation: The obligation with gaps.
            compliance_score: Current compliance score.
            
        Returns:
            Potential penalty amount in USD.
        """
        if compliance_score >= 0.9:
            return None  # No penalty for compliant obligations
        
        # Calculate penalty based on risk level and non-compliance
        base_penalty = 10000.0  # Base penalty in USD
        risk_multiplier = {
            RiskLevel.CRITICO: 1.0,
            RiskLevel.ALTO: 0.75,
            RiskLevel.MEDIO: 0.5,
            RiskLevel.BAJO: 0.25,
            RiskLevel.MINIMO: 0.1,
        }.get(obligation.riesgo, 0.5)
        
        non_compliance_factor = 1.0 - compliance_score
        penalty = base_penalty * risk_multiplier * non_compliance_factor
        
        return round(penalty, 2)
    
    def _calculate_overall_level(self, score: float) -> OverallComplianceLevel:
        """
        Calculate overall compliance level from score.
        
        Args:
            score: Overall compliance score (0.0 to 1.0).
            
        Returns:
            OverallComplianceLevel enum value.
        """
        if score >= 0.9:
            return OverallComplianceLevel.EXCELLENT
        elif score >= 0.7:
            return OverallComplianceLevel.GOOD
        elif score >= 0.5:
            return OverallComplianceLevel.FAIR
        elif score >= 0.25:
            return OverallComplianceLevel.POOR
        else:
            return OverallComplianceLevel.CRITICAL
    
    def _calculate_category_summaries(
        self,
        evaluations: list[ObligationEvaluation],
    ) -> list[CategorySummary]:
        """
        Calculate summary statistics for each category.
        
        Args:
            evaluations: List of all obligation evaluations.
            
        Returns:
            List of CategorySummary for each category.
        """
        # Group evaluations by category
        by_category: dict[ObligationCategory, list[ObligationEvaluation]] = {}
        for eval in evaluations:
            if eval.category not in by_category:
                by_category[eval.category] = []
            by_category[eval.category].append(eval)
        
        summaries: list[CategorySummary] = []
        
        for category, category_evals in by_category.items():
            total = len(category_evals)
            compliant = sum(1 for e in category_evals if e.status == ComplianceStatus.COMPLIANT)
            partial = sum(1 for e in category_evals if e.status == ComplianceStatus.PARTIAL)
            non_compliant = sum(1 for e in category_evals if e.status == ComplianceStatus.NON_COMPLIANT)
            not_applicable = sum(1 for e in category_evals if e.status == ComplianceStatus.NOT_APPLICABLE)
            
            # Calculate category score
            applicable = [e for e in category_evals if e.status != ComplianceStatus.NOT_APPLICABLE]
            if applicable:
                category_score = sum(e.compliance_score for e in applicable) / len(applicable)
            else:
                category_score = 1.0
            
            # Calculate risk exposure (use numeric values for enum values)
            risk_values = {"critico": 5, "alto": 4, "medio": 3, "bajo": 2, "minimo": 1}
            risk_exposure = sum(
                risk_values.get(e.risk_level.value, 3) * (1 - e.compliance_score)
                for e in category_evals
                if e.status != ComplianceStatus.NOT_APPLICABLE
            ) / len(category_evals)
            
            # Identify critical gaps
            critical_gaps = [
                e.obligation_name
                for e in category_evals
                if e.status == ComplianceStatus.NON_COMPLIANT and e.risk_level == RiskLevel.CRITICO
            ]
            
            summaries.append(CategorySummary(
                category=category,
                total_obligations=total,
                compliant_count=compliant,
                partial_count=partial,
                non_compliant_count=non_compliant,
                not_applicable_count=not_applicable,
                category_score=category_score,
                risk_exposure=risk_exposure,
                critical_gaps=critical_gaps,
            ))
        
        return summaries
    
    def _identify_critical_findings(
        self,
        evaluations: list[ObligationEvaluation],
    ) -> list[str]:
        """
        Identify critical findings from evaluations.
        
        Args:
            evaluations: List of all obligation evaluations.
            
        Returns:
            List of critical findings.
        """
        findings: list[str] = []
        
        # Critical obligations that are non-compliant
        for eval in evaluations:
            if eval.status == ComplianceStatus.NON_COMPLIANT and eval.risk_level == RiskLevel.CRITICO:
                findings.append(
                    f"CRÍTICO: {eval.obligation_name} no está implementada. "
                    f"Recomendación prioritaria: {eval.recommendations[0] if eval.recommendations else 'Revisar inmediatamente'}"
                )
        
        # High-risk obligations that are partial
        for eval in evaluations:
            if eval.status == ComplianceStatus.PARTIAL and eval.risk_level == RiskLevel.CRITICO:
                findings.append(
                    f"ALTO RIESGO: {eval.obligation_name} tiene cumplimiento parcial. "
                    f"Score: {eval.compliance_score:.0%}. Gaps: {', '.join(eval.gaps_found[:2])}"
                )
        
        # Missing deadlines
        for eval in evaluations:
            if eval.deadline and eval.status != ComplianceStatus.COMPLIANT:
                days_until_deadline = (eval.deadline - datetime.utcnow()).days
                if days_until_deadline < 0:
                    findings.append(
                        f"PLAZO VENCIDO: {eval.obligation_name} tenía fecha límite {eval.deadline.strftime('%d/%m/%Y')}"
                    )
                elif days_until_deadline < 30:
                    findings.append(
                        f"URGENTE: {eval.obligation_name} tiene plazo próximo ({days_until_deadline} días)"
                    )
        
        return findings[:10]  # Limit to top 10 findings
    
    def _generate_priority_actions(
        self,
        evaluations: list[ObligationEvaluation],
        include_recommendations: bool,
    ) -> list[str]:
        """
        Generate prioritized action items.
        
        Args:
            evaluations: List of all obligation evaluations.
            include_recommendations: Whether to include AI recommendations.
            
        Returns:
            List of prioritized actions.
        """
        actions: list[tuple[int, str]] = []
        
        # Sort by risk level and compliance status
        sorted_evals = sorted(
            evaluations,
            key=lambda e: (
                e.risk_level.value,
                -e.compliance_score,
                1 if e.deadline else 0,
                e.deadline.timestamp() if e.deadline else float('inf'),
            ),
        )
        
        for eval in sorted_evals[:15]:  # Top 15 priority items
            if eval.status != ComplianceStatus.COMPLIANT:
                priority = self._calculate_action_priority(eval)
                action_text = f"[{priority}] {eval.obligation_name}"
                if eval.gaps_found:
                    action_text += f": {eval.gaps_found[0]}"
                if eval.deadline:
                    action_text += f" (plazo: {eval.deadline.strftime('%d/%m/%Y')})"
                actions.append((priority, action_text))
        
        # Sort by priority and return
        actions.sort(key=lambda x: x[0])
        return [action for _, action in actions[:10]]
    
    def _calculate_action_priority(self, evaluation: ObligationEvaluation) -> int:
        """
        Calculate numeric priority for an action.
        
        Args:
            evaluation: The obligation evaluation.
            
        Returns:
            Priority number (1 = highest priority).
        """
        # Risk level to numeric value mapping
        risk_values = {"critico": 5, "alto": 4, "medio": 3, "bajo": 2, "minimo": 1}
        risk_value = risk_values.get(evaluation.risk_level.value, 3)
        
        priority = 10
        
        # Adjust by risk level
        priority -= risk_value
        
        # Adjust by compliance status
        if evaluation.status == ComplianceStatus.NON_COMPLIANT:
            priority -= 3
        elif evaluation.status == ComplianceStatus.PARTIAL:
            priority -= 1
        
        # Adjust by deadline proximity
        if evaluation.deadline:
            days_until = (evaluation.deadline - datetime.utcnow()).days
            if days_until < 0:
                priority -= 5  # Overdue
            elif days_until < 30:
                priority -= 3  # Coming soon
        
        return max(1, priority)
    
    def _calculate_penalty_risk(
        self,
        evaluations: list[ObligationEvaluation],
    ) -> tuple[float, float]:
        """
        Calculate potential penalty risk.
        
        Args:
            evaluations: List of all obligation evaluations.
            
        Returns:
            Tuple of (estimated_penalty_risk, maximum_potential_penalty).
        """
        risk = 0.0
        maximum = 0.0
        
        for eval in evaluations:
            if eval.penalty_amount:
                risk += eval.penalty_amount * (1 - eval.compliance_score)
                maximum += eval.penalty_amount
        
        return round(risk, 2), round(maximum, 2)
    
    async def _generate_overall_recommendations(
        self,
        evaluations: list[ObligationEvaluation],
        overall_score: float,
        company_data: dict,
    ) -> list[str]:
        """
        Generate overall recommendations for the organization.
        
        Args:
            evaluations: List of all obligation evaluations.
            overall_score: Overall compliance score.
            company_data: Company information.
            
        Returns:
            List of overall recommendations.
        """
        prompt = f"""
Eres un consultor experto en cumplimiento de la LOPDP de Ecuador.

Resumen del Análisis:
- Score de cumplimiento general: {overall_score:.0%}
- Nivel: {self._calculate_overall_level(overall_score).value}
- Obligaciones evaluadas: {len(evaluations)}
- No conformes: {sum(1 for e in evaluations if e.status.value == 'non_compliant')}
- Parcialmente conformes: {sum(1 for e in evaluations if e.status.value == 'partial')}

Empresa:
- Tipo: {company_data.get('company_type', 'No especificado')}
- Empleados: {company_data.get('employee_count', 0)}

Genera 5 recomendaciones estratégicas de alto nivel para mejorar el cumplimiento de la LOPDP.
Estas recomendaciones deben ser priorizadas por impacto y urgencia.

Formato: Lista numerada con texto descriptivo.
"""
        
        try:
            response = await model_selector.generate(
                prompt=prompt,
                model=self.model,
                max_tokens=768,
                temperature=0.3,
            )
            
            recommendations = self._parse_recommendations(response)
            return recommendations if recommendations else self._get_default_overall_recommendations(overall_score)
        
        except Exception as e:
            logger.error("Error generating overall recommendations", error=str(e))
            return self._get_default_overall_recommendations(overall_score)
    
    def _get_default_overall_recommendations(self, score: float) -> list[str]:
        """
        Get default overall recommendations.
        
        Args:
            score: Overall compliance score.
            
        Returns:
            List of default recommendations.
        """
        if score >= 0.7:
            return [
                "Mantener y mejorar los procesos de cumplimiento existentes",
                "Realizar auditorías periódicas para verificar conformidad",
                "Capacitar al personal en temas de protección de datos",
                "Establecer un programa de mejora continua",
                "Documentar todas las actividades de tratamiento",
            ]
        else:
            return [
                "Priorizar el cumplimiento de obligaciones críticas",
                "Contratar o designar un Delegado de Protección de Datos (DPD)",
                "Realizar una evaluación completa del estado actual",
                "Establecer un plan de acción con plazos definidos",
                "Implementar medidas de seguridad básicas de inmediato",
            ]
    
    def _assess_compliance_trajectory(
        self,
        evaluations: list[ObligationEvaluation],
        overall_score: float,
    ) -> str:
        """
        Assess the compliance trajectory.
        
        Args:
            evaluations: List of all obligation evaluations.
            overall_score: Overall compliance score.
            
        Returns:
            Trajectory description.
        """
        # Analyze trend based on evaluation results
        critical_gaps = sum(
            1 for e in evaluations
            if e.status == ComplianceStatus.NON_COMPLIANT and e.risk_level == RiskLevel.CRITICO
        )
        
        recent_improvements = sum(
            1 for e in evaluations
            if e.status == ComplianceStatus.PARTIAL and e.compliance_score > 0.5
        )
        
        if critical_gaps > 3:
            return "CRÍTICA: Se requieren acciones inmediatas para evitar sanciones"
        elif critical_gaps > 1:
            return "URGENTE: Priorizar corrección de brechas críticas en los próximos 30 días"
        elif overall_score < 0.5:
            return "EN RIESGO: Cumplimiento insuficiente, requiere plan de acción integral"
        elif recent_improvements > len(evaluations) * 0.3:
            return "MEJORANDO: Progreso positivo observado en varias áreas"
        else:
            return "ESTABLE: Mantener esfuerzos de cumplimiento actuales"
    
    async def evaluate_single_obligation(
        self,
        obligation_id: str,
        company_data: dict,
    ) -> Optional[ObligationEvaluation]:
        """
        Evaluate a single obligation.
        
        Args:
            obligation_id: The ID of the obligation to evaluate.
            company_data: Company information.
            
        Returns:
            ObligationEvaluation or None if obligation not found.
        """
        # Check cache
        cache_key = f"{obligation_id}-{hash(frozenset(company_data.items()))}"
        if cache_key in self._evaluation_cache:
            return self._evaluation_cache[cache_key]
        
        obligation = get_obligation_by_id(obligation_id)
        if not obligation:
            logger.warning("Obligation not found", obligation_id=obligation_id)
            return None
        
        evaluation = await self._evaluate_obligation(
            obligation=obligation,
            company_data=prompt_shield.sanitize(company_data),
            include_recommendations=True,
        )
        
        self._evaluation_cache[cache_key] = evaluation
        return evaluation
    
    def clear_cache(self) -> None:
        """Clear the evaluation cache."""
        self._evaluation_cache.clear()
        logger.info("GapAssessor cache cleared", company_id=self.company_id)


async def quick_gap_check(
    company_data: dict,
    company_id: str = "quick-check",
) -> dict:
    """
    Perform a quick gap check for a company.
    
    This is a simplified version for rapid assessment.
    
    Args:
        company_data: Basic company information.
        company_id: Company identifier.
        
        Returns:
            Dictionary with quick assessment results.
    """
    assessor = GapAssessor(company_id=company_id)
    
    # Only evaluate critical obligations for quick check
    critical_obligations = [
        oid for oid, obs in OBLIGACIONES_LOPDP.items()
        if obs.riesgo == RiskLevel.CRITICO
    ]
    
    result = await assessor.evaluate_company(
        company_data=company_data,
        obligations_to_evaluate=critical_obligations,
        include_recommendations=False,
    )
    
    return {
        "company_id": company_id,
        "quick_score": result.overall_score,
        "compliance_level": result.overall_level.value,
        "critical_gaps_count": result.non_compliant_count,
        "priority_actions": result.priority_actions[:5],
        "trajectory": result.compliance_trajectory,
        "risk_level": "HIGH" if result.overall_score < 0.5 else "MEDIUM" if result.overall_score < 0.7 else "LOW",
    }
