"""
Multas Calculator Module for LOPDP Penalty Assessment.

This module calculates potential penalties based on Ecuador's
Data Protection Law (LOPDP) violations, including the 1% of
annual business volume maximum penalty.

Author: Ecuador Data Guard Team
Version: 1.0.0
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional
import structlog

from .obligations import (
    ObligationCategory,
    RiskLevel,
    Obligation,
    OBLIGACIONES_LOPDP,
    get_obligation_by_id,
)


logger = structlog.get_logger(__name__)


class ViolationSeverity(Enum):
    """Severity levels for LOPDP violations."""
    LEVE = "leve"
    MODERADA = "moderada"
    GRAVE = "grave"
    MUY_GRAVE = "muy_grave"
    CRITICA = "critica"


class AggravatingFactor(Enum):
    """Aggravating factors for penalty calculation."""
    REINCIDENCIA = (1.5, "Reincidencia", "Aumentar 50%")
    BENEFICIO_ECONOMICO = (1.3, "Beneficio económico", "Aumentar 30%")
    NUMERO_TITULARES = (1.2, "Múltiples titulares afectados", "Aumentar 20%")
    DURACION_VIOLACION = (1.2, "Violación prolongada", "Aumentar 20%")
    DATOS_SENSIBLES = (1.4, "Datos sensibles involucrados", "Aumentar 40%")
    FALTA_COOPERACION = (1.3, "Falta de cooperación", "Aumentar 30%")
    BENEFICIO_TERCEROS = (1.25, "Beneficio a terceros", "Aumentar 25%")
    REPETICION = (1.5, "Repetición de falta", "Aumentar 50%")


class MitigatingFactor(Enum):
    """Mitigating factors for penalty calculation."""
    COOPERACION = (0.7, "Cooperación con investigación", "Reducir 30%")
    REMEDACION = (0.6, "Remedación voluntaria", "Reducir 40%")
    PRIMERA_INFRACCION = (0.8, "Primera infracción", "Reducir 20%")
    POLITICAS_PREVIAS = (0.85, "Políticas de cumplimiento previas", "Reducir 15%")
    CAPACITACION = (0.9, "Capacitación del personal", "Reducir 10%")
    BUENA_FE = (0.9, "Buena fe demostrada", "Reducir 10%")
    DAÑOS_MINIMOS = (0.7, "Daños mínimos a titulares", "Reducir 30%")
    INCUMPLIMIENTO_INVOLUNTARIO = (0.85, "Incumplimiento involuntario", "Reducir 15%")


@dataclass
class ViolationDetail:
    """Details of a specific violation."""
    obligation_id: str
    obligation_name: str
    article: str
    description: str
    severity: ViolationSeverity
    compliance_score: float  # 0.0 to 1.0 before violation
    days_in_violation: int
    data_subjects_affected: int
    sensitive_data_involved: bool
    economic_benefit: float  # USD obtained from violation
    is_recidivism: bool
    notes: Optional[str] = None


@dataclass
class PenaltyBreakdown:
    """Breakdown of penalty calculation for a violation."""
    violation: ViolationDetail
    base_penalty: float
    severity_multiplier: float
    volume_business_limit: float
    violation_factor: float
    total_before_adjustments: float
    aggravating_total: float
    mitigating_total: float
    final_penalty: float
    explanation: list[str]


@dataclass
class PenaltyCalculationResult:
    """Complete penalty calculation result."""
    company_id: str
    calculation_date: datetime
    annual_revenue: float
    max_penalty_1_percent: float
    total_base_penalties: float
    total_with_adjustments: float
    capped_penalty: float
    penalty_breakdowns: list[PenaltyBreakdown]
    violations_summary: dict
    recommendations: list[str]
    payment_deadline: datetime
    appeals_deadline: datetime
    calculation_version: str = "1.0.0"


# Base penalties by violation type (in USD)
BASE_PENALTIES = {
    ViolationSeverity.LEVE: 500,
    ViolationSeverity.MODERADA: 2000,
    ViolationSeverity.GRAVE: 5000,
    ViolationSeverity.MUY_GRAVE: 15000,
    ViolationSeverity.CRITICA: 50000,
}

# Severity multipliers for different obligation risks
SEVERITY_MAPPING = {
    RiskLevel.MINIMO: ViolationSeverity.LEVE,
    RiskLevel.BAJO: ViolationSeverity.MODERADA,
    RiskLevel.MEDIO: ViolationSeverity.GRAVE,
    RiskLevel.ALTO: ViolationSeverity.MUY_GRAVE,
    RiskLevel.CRITICO: ViolationSeverity.CRITICA,
}


class MultasCalculator:
    """
    Calculator for LOPDP Penalties.
    
    This class calculates potential penalties for violations of
    Ecuador's Data Protection Law (LOPDP), including the 1% of
    annual business volume maximum penalty.
    
    Attributes:
        company_id: The unique identifier of the company.
        annual_revenue: Annual business volume in USD.
    """
    
    def __init__(
        self,
        company_id: str,
        annual_revenue: float = 1000000.0,
    ):
        """
        Initialize the Multas Calculator.
        
        Args:
            company_id: The unique identifier of the company.
            annual_revenue: Annual business volume in USD.
        """
        self.company_id = company_id
        self.annual_revenue = annual_revenue
        self.max_penalty_1_percent = annual_revenue * 0.01
        
        logger.info(
            "MultasCalculator initialized",
            company_id=company_id,
            annual_revenue=annual_revenue,
            max_penalty=self.max_penalty_1_percent,
        )
    
    def calculate_penalties(
        self,
        violations: list[ViolationDetail],
        aggravating_factors: Optional[list[AggravatingFactor]] = None,
        mitigating_factors: Optional[list[MitigatingFactor]] = None,
    ) -> PenaltyCalculationResult:
        """
        Calculate penalties for all violations.
        
        Args:
            violations: List of violation details.
            aggravating_factors: List of aggravating factors (optional).
            mitigating_factors: List of mitigating factors (optional).
            
        Returns:
            PenaltyCalculationResult with complete penalty breakdown.
        """
        logger.info(
            "Calculating penalties",
            company_id=self.company_id,
            violations_count=len(violations),
        )
        
        # Initialize factors
        agg_factors = aggravating_factors or []
        mit_factors = mitigating_factors or []
        
        # Calculate breakdown for each violation
        penalty_breakdowns: list[PenaltyBreakdown] = []
        total_base = 0.0
        
        for violation in violations:
            breakdown = self._calculate_single_penalty(
                violation=violation,
                global_aggravating=agg_factors,
                global_mitigating=mit_factors,
            )
            penalty_breakdowns.append(breakdown)
            total_base += breakdown.base_penalty
        
        # Calculate totals
        total_with_adjustments = sum(b.final_penalty for b in penalty_breakdowns)
        capped_penalty = min(total_with_adjustments, self.max_penalty_1_percent)
        
        # Generate violations summary
        violations_summary = self._generate_violations_summary(violations)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(penalty_breakdowns, capped_penalty)
        
        # Calculate deadlines
        payment_deadline = datetime.utcnow() + timedelta(days=30)
        appeals_deadline = datetime.utcnow() + timedelta(days=15)
        
        return PenaltyCalculationResult(
            company_id=self.company_id,
            calculation_date=datetime.utcnow(),
            annual_revenue=self.annual_revenue,
            max_penalty_1_percent=self.max_penalty_1_percent,
            total_base_penalties=total_base,
            total_with_adjustments=total_with_adjustments,
            capped_penalty=capped_penalty,
            penalty_breakdowns=penalty_breakdowns,
            violations_summary=violations_summary,
            recommendations=recommendations,
            payment_deadline=payment_deadline,
            appeals_deadline=appeals_deadline,
        )
    
    def _calculate_single_penalty(
        self,
        violation: ViolationDetail,
        global_aggravating: list[AggravatingFactor],
        global_mitigating: list[MitigatingFactor],
    ) -> PenaltyBreakdown:
        """
        Calculate penalty for a single violation.
        
        Args:
            violation: The violation details.
            global_aggravating: Global aggravating factors.
            global_mitigating: Global mitigating factors.
            
        Returns:
            PenaltyBreakdown for the violation.
        """
        # Determine base penalty from severity
        base_penalty = BASE_PENALTIES.get(violation.severity, 500)
        
        # Calculate severity multiplier
        severity_multiplier = self._get_severity_multiplier(violation.severity)
        
        # Calculate violation factor (based on days in violation and data subjects)
        violation_factor = self._calculate_violation_factor(violation)
        
        # Calculate initial penalty
        total_before = base_penalty * severity_multiplier * violation_factor
        
        # Calculate limits
        volume_business_limit = self.max_penalty_1_percent
        
        # Apply aggravating factors
        aggravating_total = 1.0
        explanation_agg: list[str] = []
        
        # Check violation-specific aggravating factors
        if violation.is_recidivism:
            factor = AggravatingFactor.REINCIDENCIA
            aggravating_total *= factor.value[0]
            explanation_agg.append(f"Reincidencia: +{int((factor.value[0] - 1) * 100)}%")
        
        if violation.economic_benefit > 0:
            factor = AggravatingFactor.BENEFICIO_ECONOMICO
            aggravating_total *= factor.value[0]
            explanation_agg.append(f"Beneficio económico ${violation.economic_benefit:,.2f}: +{int((factor.value[0] - 1) * 100)}%")
        
        if violation.data_subjects_affected > 100:
            factor = AggravatingFactor.NUMERO_TITULARES
            aggravating_total *= factor.value[0]
            explanation_agg.append(f"{violation.data_subjects_affected} titulares afectados: +{int((factor.value[0] - 1) * 100)}%")
        
        if violation.days_in_violation > 30:
            factor = AggravatingFactor.DURACION_VIOLACION
            aggravating_total *= factor.value[0]
            explanation_agg.append(f"Violación prolongada ({violation.days_in_violation} días): +{int((factor.value[0] - 1) * 100)}%")
        
        if violation.sensitive_data_involved:
            factor = AggravatingFactor.DATOS_SENSIBLES
            aggravating_total *= factor.value[0]
            explanation_agg.append("Datos sensibles involucrados: +40%")
        
        # Apply mitigating factors
        mitigating_total = 1.0
        explanation_mit: list[str] = []
        
        # Check violation-specific mitigating factors
        if violation.compliance_score > 0.7:
            factor = MitigatingFactor.POLITICAS_PREVIAS
            mitigating_total *= factor.value[0]
            explanation_mit.append(f"Policies previas ({violation.compliance_score:.0%}): -{int((1 - factor.value[0]) * 100)}%")
        
        # Calculate final penalty with adjustments
        adjusted_penalty = total_before * aggravating_total * mitigating_total
        
        # Cap at volume business limit for this violation
        final_penalty = min(adjusted_penalty, self.max_penalty_1_percent)
        
        # Build explanation
        explanation = [
            f"Base: ${base_penalty:,.2f} ({violation.severity.value})",
            f"Mult. severidad: {severity_multiplier:.2f}x",
            f"Factor violación: {violation_factor:.2f}x",
        ]
        
        if explanation_agg:
            explanation.extend(explanation_agg)
        else:
            explanation.append("Sin agravantes específicos")
        
        if explanation_mit:
            explanation.extend(explanation_mit)
        else:
            explanation.append("Sin atenuantes específicos")
        
        explanation.append(f"Antes de límites: ${adjusted_penalty:,.2f}")
        explanation.append(f"Limitado al 1% ({self.max_penalty_1_percent:,.2f}): ${final_penalty:,.2f}")
        
        return PenaltyBreakdown(
            violation=violation,
            base_penalty=base_penalty,
            severity_multiplier=severity_multiplier,
            volume_business_limit=volume_business_limit,
            violation_factor=violation_factor,
            total_before_adjustments=total_before,
            aggravating_total=aggravating_total,
            mitigating_total=mitigating_total,
            final_penalty=final_penalty,
            explanation=explanation,
        )
    
    def _get_severity_multiplier(self, severity: ViolationSeverity) -> float:
        """
        Get multiplier for severity level.
        
        Args:
            severity: The violation severity.
            
        Returns:
            Multiplier value.
        """
        multipliers = {
            ViolationSeverity.LEVE: 1.0,
            ViolationSeverity.MODERADA: 1.5,
            ViolationSeverity.GRAVE: 2.0,
            ViolationSeverity.MUY_GRAVE: 3.0,
            ViolationSeverity.CRITICA: 5.0,
        }
        return multipliers.get(severity, 1.0)
    
    def _calculate_violation_factor(self, violation: ViolationDetail) -> float:
        """
        Calculate violation factor based on circumstances.
        
        Args:
            violation: The violation details.
            
        Returns:
            Violation factor multiplier.
        """
        factor = 1.0
        
        # Duration factor
        if violation.days_in_violation > 365:
            factor *= 2.0
        elif violation.days_in_violation > 180:
            factor *= 1.5
        elif violation.days_in_violation > 90:
            factor *= 1.25
        elif violation.days_in_violation > 30:
            factor *= 1.1
        
        # Data subjects factor
        if violation.data_subjects_affected > 10000:
            factor *= 2.0
        elif violation.data_subjects_affected > 1000:
            factor *= 1.5
        elif violation.data_subjects_affected > 100:
            factor *= 1.2
        
        # Sensitive data factor
        if violation.sensitive_data_involved:
            factor *= 1.5
        
        # Economic benefit factor
        if violation.economic_benefit > 100000:
            factor *= 2.0
        elif violation.economic_benefit > 10000:
            factor *= 1.5
        
        # Recidivism factor
        if violation.is_recidivism:
            factor *= 1.5
        
        return factor
    
    def _generate_violations_summary(self, violations: list[ViolationDetail]) -> dict:
        """
        Generate summary statistics for violations.
        
        Args:
            violations: List of violations.
            
        Returns:
            Dictionary with violation statistics.
        """
        by_severity: dict[str, int] = {}
        by_category: dict[str, int] = {}
        total_days = 0
        total_affected = 0
        
        for v in violations:
            # By severity
            severity = v.severity.value
            by_severity[severity] = by_severity.get(severity, 0) + 1
            
            total_days += v.days_in_violation
            total_affected += v.data_subjects_affected
        
        return {
            "total_violations": len(violations),
            "by_severity": by_severity,
            "total_days_in_violation": total_days,
            "total_data_subjects_affected": total_affected,
        }
    
    def _generate_recommendations(
        self,
        breakdowns: list[PenaltyBreakdown],
        total_penalty: float,
    ) -> list[str]:
        """
        Generate recommendations based on penalty calculation.
        
        Args:
            breakdowns: List of penalty breakdowns.
            total_penalty: Total calculated penalty.
            
        Returns:
            List of recommendations.
        """
        recommendations: list[str] = []
        
        # Critical violations recommendations
        critical_breakdowns = [
            b for b in breakdowns
            if b.violation.severity == ViolationSeverity.CRITICA
        ]
        
        if critical_breakdowns:
            recommendations.append(
                "URGENTE: Abordar inmediatamente las violaciones críticas que representan "
                f"${sum(b.final_penalty for b in critical_breakdowns):,.2f} del total de la sanción."
            )
        
        # High penalty recommendations
        if total_penalty > self.max_penalty_1_percent * 0.5:
            recommendations.append(
                f"ALERTA: La sanción potencial de ${total_penalty:,.2f} representa más del 50% "
                "del límite máximo (1% del volumen de negocio). "
                "Se recomienda buscar asesoría legal especializada."
            )
        
        # Remediation recommendations
        recommendations.append(
            "Considerar medidas de remediación voluntaria para reducir la sanción "
            "(hasta 40% de reducción según la LOPDP)."
        )
        
        # Compliance program recommendations
        recommendations.append(
            "Implementar un programa de cumplimiento de protección de datos "
            "para prevenir futuras violaciones."
        )
        
        # Documentation recommendations
        recommendations.append(
            "Documentar todas las medidas correctivas implementadas "
            "para demostrar buena fe ante la SPDP."
        )
        
        return recommendations
    
    def calculate_single_violation_penalty(
        self,
        obligation_id: str,
        compliance_score: float,
        days_in_violation: int = 0,
        data_subjects_affected: int = 0,
        sensitive_data: bool = False,
        recidivism: bool = False,
    ) -> float:
        """
        Calculate penalty for a single obligation violation.
        
        Args:
            obligation_id: The obligation ID that was violated.
            compliance_score: Current compliance score (0.0 to 1.0).
            days_in_violation: Number of days in violation.
            data_subjects_affected: Number of data subjects affected.
            sensitive_data: Whether sensitive data was involved.
            recidivism: Whether this is a repeat violation.
            
        Returns:
            Calculated penalty amount in USD.
        """
        obligation = get_obligation_by_id(obligation_id)
        if not obligation:
            return 0.0
        
        # Determine severity based on obligation risk
        severity = SEVERITY_MAPPING.get(obligation.riesgo, ViolationSeverity.GRAVE)
        
        # Create violation detail
        violation = ViolationDetail(
            obligation_id=obligation_id,
            obligation_name=obligation.descripcion,
            article=obligation.articulo,
            description=f"Incumplimiento de {obligation.descripcion}",
            severity=severity,
            compliance_score=compliance_score,
            days_in_violation=days_in_violation,
            data_subjects_affected=data_subjects_affected,
            sensitive_data_involved=sensitive_data,
            economic_benefit=0,
            is_recidivism=recidivism,
        )
        
        # Calculate penalty
        breakdown = self._calculate_single_penalty(
            violation=violation,
            global_aggravating=[],
            global_mitigating=[],
        )
        
        return breakdown.final_penalty
    
    def estimate_penalty_risk(
        self,
        gap_analysis_result: dict,
    ) -> dict:
        """
        Estimate penalty risk based on gap analysis results.
        
        Args:
            gap_analysis_result: Results from gap analysis.
            
        Returns:
            Dictionary with penalty risk estimation.
        """
        # Extract non-compliant obligations
        non_compliant = gap_analysis_result.get("non_compliant", [])
        partial_compliant = gap_analysis_result.get("partial_compliant", [])
        
        # Estimate penalties for non-compliant obligations
        estimated_penalties = []
        
        for obligation_id in non_compliant:
            penalty = self.calculate_single_violation_penalty(
                obligation_id=obligation_id,
                compliance_score=0.0,
                days_in_violation=180,  # Assume 6 months
                data_subjects_affected=100,
            )
            estimated_penalties.append(penalty)
        
        # Partial compliant with lower penalties
        for obligation_id in partial_compliant:
            penalty = self.calculate_single_violation_penalty(
                obligation_id=obligation_id,
                compliance_score=0.5,
                days_in_violation=90,
            )
            estimated_penalties.append(penalty * 0.5)  # Reduced for partial compliance
        
        total_estimated = sum(estimated_penalties)
        capped_estimated = min(total_estimated, self.max_penalty_1_percent)
        
        return {
            "company_id": self.company_id,
            "annual_revenue": self.annual_revenue,
            "max_penalty_1_percent": self.max_penalty_1_percent,
            "total_estimated_penalty": total_estimated,
            "capped_estimated_penalty": capped_estimated,
            "percentage_of_revenue": (capped_estimated / self.annual_revenue * 100) if self.annual_revenue > 0 else 0,
            "risk_level": "HIGH" if capped_estimated > self.max_penalty_1_percent * 0.3 else "MEDIUM" if capped_estimated > self.max_penalty_1_percent * 0.1 else "LOW",
        }


# Import timedelta at module level
from datetime import timedelta


def quick_penalty_estimate(
    company_data: dict,
    company_id: str = "quick-check",
) -> dict:
    """
    Perform a quick penalty estimate for a company.
    
    This is a simplified version for rapid assessment.
    
    Args:
        company_data: Basic company information.
        company_id: Company identifier.
        
    Returns:
        Dictionary with quick penalty estimate.
    """
    annual_revenue = company_data.get("annual_revenue", 1000000)
    calculator = MultasCalculator(company_id=company_id, annual_revenue=annual_revenue)
    
    # Get non-compliant obligations from company data
    non_compliant = company_data.get("non_compliant_obligations", [])
    
    result = calculator.estimate_penalty_risk({"non_compliant": non_compliant})
    
    return {
        "company_id": company_id,
        "annual_revenue": annual_revenue,
        "max_penalty_1_percent": result["max_penalty_1_percent"],
        "estimated_penalty": result["capped_estimated_penalty"],
        "percentage_of_revenue": result["percentage_of_revenue"],
        "risk_level": result["risk_level"],
    }
