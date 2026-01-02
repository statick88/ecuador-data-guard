"""
Risk Matrix Generator for LOPDP Compliance.

This module implements the risk matrix methodology as defined by SPDP
(Superintendencia de Protección de Datos Personales) for evaluating
data protection risks in Ecuador.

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
    OBLIGACIONES_LOPDP,
    get_obligation_by_id,
)


logger = structlog.get_logger(__name__)


class RiskProbability(Enum):
    """Risk probability levels for SPDP methodology."""
    RARO = (1, "Raro", 0.05)           # Muy improbable que ocurra
    IMPROBABLE = (2, "Improbable", 0.2) # Poco probable que ocurra
    POSIBLE = (3, "Posible", 0.5)       # Puede ocurrir ocasionalmente
    PROBABLE = (4, "Probable", 0.7)     # Probablemente ocurrirá
    CASI_SEGURO = (5, "Casi seguro", 0.9)  # Ocurrirá casi seguro


class RiskImpact(Enum):
    """Risk impact levels for SPDP methodology."""
    MINIMO = (1, "Mínimo", 0.1)         # Impacto insignificante
    MENOR = (2, "Menor", 0.25)          # Impacto limitado
    MODERADO = (3, "Moderado", 0.5)     # Impacto significativo
    MAYOR = (4, "Mayor", 0.75)          # Impacto grave
    CATASTROFICO = (5, "Catastrófico", 1.0)  # Impacto muy grave


@dataclass
class RiskCell:
    """Represents a single cell in the risk matrix."""
    probability: RiskProbability
    impact: RiskImpact
    risk_score: int  # probability * impact
    risk_level: str  # Risk level as string (MINIMO, BAJO, MEDIO, ALTO, CRITICO)
    color: str  # Traffic light color
    description: str
    requires_immediate_action: bool
    action_priority: str  # INMEDIATO, URGENTE, PLANIFICADO, MONITOREAR


@dataclass
class RiskMatrixRow:
    """Represents a row in the risk matrix (by probability)."""
    probability: RiskProbability
    cells: list[RiskCell]
    max_risk_score: int
    average_risk_score: float


@dataclass
class RiskMatrixColumn:
    """Represents a column in the risk matrix (by impact)."""
    impact: RiskImpact
    cells: list[RiskCell]
    max_risk_score: int
    average_risk_score: float


@dataclass
class RiskItem:
    """Individual risk item for an obligation."""
    obligation_id: str
    obligation_name: str
    category: ObligationCategory
    inherent_probability: RiskProbability
    inherent_impact: RiskImpact
    inherent_risk_score: int
    inherent_risk_level: str
    current_controls: list[str]
    residual_probability: RiskProbability
    residual_impact: RiskImpact
    residual_risk_score: int
    residual_risk_level: str
    risk_reduction: float  # Percentage reduction
    mitigation_actions: list[str]
    owner: Optional[str] = None
    deadline: Optional[datetime] = None
    status: str = "pending"


@dataclass
class RiskMatrixResult:
    """Complete risk matrix analysis result."""
    company_id: str
    analysis_date: datetime
    matrix: list[list[RiskCell]]  # 5x5 matrix
    risk_items: list[RiskItem]
    total_risks: int
    high_risks: int
    medium_risks: int
    low_risks: int
    average_inherent_risk: float
    average_residual_risk: float
    risk_reduction_percentage: float
    critical_findings: list[str]
    recommendations: list[str]
    traffic_light_summary: dict  # {"red": count, "yellow": count, "green": count}
    next_review_date: datetime
    matrix_version: str = "1.0.0"


# Risk level thresholds based on SPDP methodology
RISK_THRESHOLDS = {
    (1, 4): ("MINIMO", "green", False, "MONITOREAR"),
    (5, 9): ("BAJO", "green", False, "MONITOREAR"),
    (10, 14): ("MEDIO", "yellow", True, "PLANIFICADO"),
    (15, 19): ("ALTO", "orange", True, "URGENTE"),
    (20, 25): ("CRITICO", "red", True, "INMEDIATO"),
}


class RiskMatrixGenerator:
    """
    Risk Matrix Generator for LOPDP Compliance.
    
    This class implements the SPDP risk assessment methodology for
    evaluating data protection risks in Ecuadorian organizations.
    
    Attributes:
        company_id: The unique identifier of the company.
    """
    
    def __init__(self, company_id: str):
        """
        Initialize the Risk Matrix Generator.
        
        Args:
            company_id: The unique identifier of the company.
        """
        self.company_id = company_id
        
        # Mapping from Obligation risk to probability/impact defaults
        self._obligation_risk_mapping = {
            RiskLevel.CRITICO: (RiskProbability.CASI_SEGURO, RiskImpact.CATASTROFICO),
            RiskLevel.ALTO: (RiskProbability.PROBABLE, RiskImpact.MAYOR),
            RiskLevel.MEDIO: (RiskProbability.POSIBLE, RiskImpact.MODERADO),
            RiskLevel.BAJO: (RiskProbability.IMPROBABLE, RiskImpact.MENOR),
            RiskLevel.MINIMO: (RiskProbability.RARO, RiskImpact.MINIMO),
        }
        
        logger.info(
            "RiskMatrixGenerator initialized",
            company_id=company_id,
        )
    
    def generate_matrix(
        self,
        gap_analysis_results: Optional[dict] = None,
        company_data: Optional[dict] = None,
    ) -> RiskMatrixResult:
        """
        Generate a complete risk matrix for the company.
        
        Args:
            gap_analysis_results: Results from gap analysis (optional).
            company_data: Additional company information (optional).
            
        Returns:
            RiskMatrixResult containing complete risk assessment.
        """
        logger.info(
            "Generating risk matrix",
            company_id=self.company_id,
        )
        
        # Generate the 5x5 risk matrix
        matrix = self._create_risk_matrix()
        
        # Generate risk items for each obligation
        risk_items = self._generate_risk_items(gap_analysis_results, company_data)
        
        # Calculate summary statistics
        total_risks = len(risk_items)
        high_risks = sum(1 for r in risk_items if r.residual_risk_level in ["ALTO", "CRITICO"])
        medium_risks = sum(1 for r in risk_items if r.residual_risk_level == "MEDIO")
        low_risks = sum(1 for r in risk_items if r.residual_risk_level in ["MINIMO", "BAJO"])
        
        # Calculate average risks
        if risk_items:
            avg_inherent = sum(r.inherent_risk_score for r in risk_items) / total_risks
            avg_residual = sum(r.residual_risk_score for r in risk_items) / total_risks
            risk_reduction = ((avg_inherent - avg_residual) / avg_inherent * 100) if avg_inherent > 0 else 0
        else:
            avg_inherent = 0
            avg_residual = 0
            risk_reduction = 0
        
        # Generate critical findings
        critical_findings = self._identify_critical_findings(risk_items)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(risk_items, critical_findings)
        
        # Calculate traffic light summary
        traffic_light = self._calculate_traffic_light(risk_items)
        
        # Set next review date (1 month for high risk, 3 months otherwise)
        if high_risks > 0:
            next_review = datetime.utcnow() + timedelta(days=30)
        else:
            next_review = datetime.utcnow() + timedelta(days=90)
        
        return RiskMatrixResult(
            company_id=self.company_id,
            analysis_date=datetime.utcnow(),
            matrix=matrix,
            risk_items=risk_items,
            total_risks=total_risks,
            high_risks=high_risks,
            medium_risks=medium_risks,
            low_risks=low_risks,
            average_inherent_risk=avg_inherent,
            average_residual_risk=avg_residual,
            risk_reduction_percentage=risk_reduction,
            critical_findings=critical_findings,
            recommendations=recommendations,
            traffic_light_summary=traffic_light,
            next_review_date=next_review,
        )
    
    def _create_risk_matrix(self) -> list[list["RiskCell"]]:
        """
        Create the 5x5 risk matrix based on SPDP methodology.
        
        Returns:
            5x5 matrix of RiskCell objects.
        """
        matrix: list[list[RiskCell]] = []
        
        probabilities = list(RiskProbability)
        impacts = list(RiskImpact)
        
        # Create matrix rows (by probability)
        for prob in probabilities:
            row: list[RiskCell] = []
            
            # Create matrix columns (by impact)
            for impact in impacts:
                risk_score = prob.value[0] * impact.value[0]
                risk_level, color, requires_action, priority = self._calculate_risk_level(risk_score)
                
                cell = RiskCell(
                    probability=prob,
                    impact=impact,
                    risk_score=risk_score,
                    risk_level=risk_level,
                    color=color,
                    description=f"{prob.value[1]} / {impact.value[1]}",
                    requires_immediate_action=requires_action,
                    action_priority=priority,
                )
                row.append(cell)
            
            matrix.append(row)
        
        return matrix
    
    def _calculate_risk_level(
        self,
        risk_score: int,
    ) -> tuple[str, str, bool, str]:
        """
        Calculate risk level from risk score.
        
        Args:
            risk_score: The risk score (probability * impact).
            
        Returns:
            Tuple of (risk_level, color, requires_action, priority).
        """
        for (min_score, max_score), (level, color, action, priority) in RISK_THRESHOLDS.items():
            if min_score <= risk_score <= max_score:
                return level, color, action, priority
        
        # Default to low risk
        return "MINIMO", "green", False, "MONITOREAR"
    
    def _generate_risk_items(
        self,
        gap_analysis_results: Optional[dict],
        company_data: Optional[dict],
    ) -> list[RiskItem]:
        """
        Generate risk items for each LOPDP obligation.
        
        Args:
            gap_analysis_results: Results from gap analysis.
            company_data: Additional company information.
            
        Returns:
            List of RiskItem objects.
        """
        risk_items: list[RiskItem] = []
        
        for obligation_id, obligation in OBLIGACIONES_LOPDP.items():
            # Determine inherent risk based on obligation risk level
            inherent_prob, inherent_impact = self._obligation_risk_mapping.get(
                obligation.riesgo,
                (RiskProbability.POSIBLE, RiskImpact.MODERADO),
            )
            
            inherent_score = inherent_prob.value[0] * inherent_impact.value[0]
            inherent_level, _, _, _ = self._calculate_risk_level(inherent_score)
            
            # Determine residual risk (after current controls)
            # If company has good controls, reduce risk
            compliance_factor = self._calculate_compliance_factor(gap_analysis_results, obligation_id)
            
            residual_prob_score = max(1, inherent_prob.value[0] - compliance_factor)
            residual_impact_score = max(1, inherent_impact.value[0] - (compliance_factor * 0.5))
            
            residual_prob = RiskProbability(residual_prob_score) if 1 <= residual_prob_score <= 5 else RiskProbability.POSIBLE
            residual_impact = RiskImpact(residual_impact_score) if 1 <= residual_impact_score <= 5 else RiskImpact.MODERADO
            
            residual_score = residual_prob.value[0] * residual_impact.value[0]
            residual_level, _, _, _ = self._calculate_risk_level(residual_score)
            
            # Calculate risk reduction
            risk_reduction = ((inherent_score - residual_score) / inherent_score * 100) if inherent_score > 0 else 0
            
            # Generate mitigation actions
            mitigation_actions = self._generate_mitigation_actions(obligation)
            
            risk_item = RiskItem(
                obligation_id=obligation_id,
                obligation_name=obligation.descripcion,
                category=obligation.categoria,
                inherent_probability=inherent_prob,
                inherent_impact=inherent_impact,
                inherent_risk_score=inherent_score,
                inherent_risk_level=inherent_level,
                current_controls=self._get_current_controls(gap_analysis_results, obligation_id),
                residual_probability=residual_prob,
                residual_impact=residual_impact,
                residual_risk_score=residual_score,
                residual_risk_level=residual_level,
                risk_reduction=risk_reduction,
                mitigation_actions=mitigation_actions,
                deadline=datetime.utcnow() + timedelta(days=obligation.plazo_dias) if obligation.plazo_dias else None,
            )
            
            risk_items.append(risk_item)
        
        return risk_items
    
    def _calculate_compliance_factor(
        self,
        gap_analysis_results: Optional[dict],
        obligation_id: str,
    ) -> float:
        """
        Calculate compliance factor for an obligation.
        
        Args:
            gap_analysis_results: Results from gap analysis.
            obligation_id: The obligation ID.
            
        Returns:
            Compliance factor (0.0 to 2.0).
        """
        if not gap_analysis_results:
            return 0.5  # Default moderate compliance
        
        # Extract compliance score from gap analysis results
        compliance_scores = gap_analysis_results.get("compliance_scores", {})
        score = compliance_scores.get(obligation_id, 0.5)
        
        # Convert 0-1 score to 0-2 factor
        return score * 2
    
    def _get_current_controls(
        self,
        gap_analysis_results: Optional[dict],
        obligation_id: str,
    ) -> list[str]:
        """
        Get current controls for an obligation.
        
        Args:
            gap_analysis_results: Results from gap analysis.
            obligation_id: The obligation ID.
            
        Returns:
            List of current control descriptions.
        """
        if not gap_analysis_results:
            return ["No se ha evaluado"]
        
        controls = gap_analysis_results.get("controls", {}).get(obligation_id, [])
        return controls if controls else ["Sin controles documentados"]
    
    def _generate_mitigation_actions(self, obligation) -> list[str]:
        """
        Generate mitigation actions for an obligation.
        
        Args:
            obligation: The obligation.
            
        Returns:
            List of mitigation action descriptions.
        """
        actions = []
        
        # Generate actions based on obligation type
        if obligation.categoria == ObligationCategory.DELEGADO_DPD:
            actions = [
                "Designar un DPD interno o externo",
                "Completar registro ante la SPDP",
                "Proveer recursos adecuados al DPD",
                "Establecer canales de comunicación con la alta dirección",
            ]
        elif obligation.categoria == ObligationCategory.DOCUMENTACION:
            actions = [
                "Completar documentación requerida",
                "Establecer proceso de actualización periódica",
                "Asignar responsable de mantenimiento",
                "Implementar sistema de gestión documental",
            ]
        elif obligation.categoria == ObligationCategory.SEGURIDAD:
            actions = [
                "Implementar medidas técnicas de seguridad",
                "Establecer políticas de control de acceso",
                "Realizar auditorías de seguridad periódicas",
                "Capacitar al personal en seguridad",
            ]
        elif obligation.categoria == ObligationCategory.DERECHOS_TITULARES:
            actions = [
                "Implementar proceso de atención de solicitudes",
                "Establecer plazos de respuesta",
                "Capacitar al personal en derechos ARCO",
                "Crear canales de comunicación claros",
            ]
        else:
            actions = [
                "Evaluar requisitos específicos",
                "Implementar controles apropiados",
                "Documentar procedimientos",
                "Realizar seguimiento periódico",
            ]
        
        return actions
    
    def _identify_critical_findings(self, risk_items: list[RiskItem]) -> list[str]:
        """
        Identify critical findings from risk items.
        
        Args:
            risk_items: List of risk items.
            
        Returns:
            List of critical finding descriptions.
        """
        findings: list[str] = []
        
        # High residual risks
        for risk in risk_items:
            if risk.residual_risk_level in ["CRITICO", "ALTO"]:
                findings.append(
                    f"RIESGO {risk.residual_risk_level}: {risk.obligation_name} "
                    f"(Score residual: {risk.residual_risk_score}) - "
                    f"Acción requerida: {risk.mitigation_actions[0] if risk.mitigation_actions else 'Revisar'}"
                )
        
        # Untreated high inherent risks
        for risk in risk_items:
            if risk.inherent_risk_level in ["CRITICO", "ALTO"] and risk.risk_reduction < 30:
                findings.append(
                    f"RIESGO NO TRATADO: {risk.obligation_name} tiene riesgo inherente {risk.inherent_risk_level} "
                    f"con solo {risk.risk_reduction:.0f}% de reducción. "
                    f"Se requieren controles adicionales."
                )
        
        # Past deadlines
        for risk in risk_items:
            if risk.deadline and risk.deadline < datetime.utcnow():
                findings.append(
                    f"PLAZO VENCIDO: {risk.obligation_name} tenía fecha límite {risk.deadline.strftime('%d/%m/%Y')}"
                )
        
        return findings[:10]  # Limit to top 10
    
    def _generate_recommendations(
        self,
        risk_items: list[RiskItem],
        critical_findings: list[str],
    ) -> list[str]:
        """
        Generate recommendations based on risk assessment.
        
        Args:
            risk_items: List of risk items.
            critical_findings: List of critical findings.
            
        Returns:
            List of recommendation descriptions.
        """
        recommendations: list[str] = []
        
        # Prioritize by residual risk level
        sorted_risks = sorted(risk_items, key=lambda r: r.residual_risk_score, reverse=True)
        
        for risk in sorted_risks[:5]:
            if risk.residual_risk_level in ["CRITICO", "ALTO"]:
                recommendations.append(
                    f"PRIORIDAD {risk.residual_risk_level}: "
                    f"Implementar controls para {risk.obligation_name}. "
                    f"Acción: {risk.mitigation_actions[0] if risk.mitigation_actions else 'Revisar controls'}."
                )
        
        # Add general recommendations
        high_risks = sum(1 for r in risk_items if r.residual_risk_level == "CRITICO")
        if high_risks > 0:
            recommendations.append(
                f"URGENTE: Abordar {high_risks} riesgo(s) crítico(s) identificados. "
                "Se recomienda asignar recursos inmediatos y establecer un plan de acción con fechas límite."
            )
        
        # Add monitoring recommendations
        recommendations.append(
            "Establecer proceso de monitoreo continuo de riesgos "
            "con revisión trimestral de la matriz de riesgos."
        )
        
        return recommendations[:10]
    
    def _calculate_traffic_light(self, risk_items: list[RiskItem]) -> dict:
        """
        Calculate traffic light summary for risks.
        
        Args:
            risk_items: List of risk items.
            
        Returns:
            Dictionary with red, yellow, green counts.
        """
        traffic_light = {"red": 0, "orange": 0, "yellow": 0, "green": 0}
        
        for risk in risk_items:
            if risk.residual_risk_level == "CRITICO":
                traffic_light["red"] += 1
            elif risk.residual_risk_level == "ALTO":
                traffic_light["orange"] += 1
            elif risk.residual_risk_level == "MEDIO":
                traffic_light["yellow"] += 1
            else:
                traffic_light["green"] += 1
        
        return traffic_light
    
    def get_cell_at(
        self,
        matrix: list[list["RiskCell"]],
        probability: RiskProbability,
        impact: RiskImpact,
    ) -> Optional["RiskCell"]:
        """
        Get a specific cell from the matrix.
        
        Args:
            matrix: The risk matrix.
            probability: The probability level.
            impact: The impact level.
            
        Returns:
            RiskCell at the specified position or None.
        """
        prob_index = list(RiskProbability).index(probability)
        impact_index = list(RiskImpact).index(impact)
        
        if 0 <= prob_index < len(matrix) and 0 <= impact_index < len(matrix[prob_index]):
            return matrix[prob_index][impact_index]
        
        return None
    
    def export_matrix_ascii(self, matrix: list[list["RiskCell"]]) -> str:
        """
        Export the risk matrix as ASCII art.
        
        Args:
            matrix: The risk matrix.
            
        Returns:
            ASCII representation of the matrix.
        """
        lines = []
        
        # Header
        header = "       " + "  ".join(f"{imp.value[0]}.{imp.value[1][:4]:>5}" for imp in RiskImpact)
        lines.append(header)
        lines.append("-" * len(header))
        
        # Rows
        for i, row in enumerate(matrix):
            prob_label = f"{row[0].probability.value[0]}.{row[0].probability.value[1][:4]:>5}"
            cells = "  ".join(f"{cell.risk_score:>3}" for cell in row)
            colors = "  ".join(f"{cell.color[0].upper():>3}" for cell in row)
            lines.append(f"{prob_label} | {cells}")
            lines.append(f"       | {colors}")
            lines.append("-" * len(header))
        
        # Legend
        lines.append("")
        lines.append("LEYENDA:")
        lines.append("  R = Rojo (Riesgo Crítico - Acción Inmediata)")
        lines.append("  O = Naranja (Riesgo Alto - Acción Urgente)")
        lines.append("  A = Amarillo (Riesgo Medio - Planificación Requerida)")
        lines.append("  V = Verde (Riesgo Bajo/Mínimo - Monitoreo)")
        
        return "\n".join(lines)


# Import timedelta at module level
from datetime import timedelta


def quick_risk_check(
    company_data: dict,
    company_id: str = "quick-check",
) -> dict:
    """
    Perform a quick risk check for a company.
    
    This is a simplified version for rapid assessment.
    
    Args:
        company_data: Basic company information.
        company_id: Company identifier.
        
        Returns:
            Dictionary with quick risk assessment results.
    """
    generator = RiskMatrixGenerator(company_id=company_id)
    result = generator.generate_matrix(company_data=company_data)
    
    return {
        "company_id": company_id,
        "total_risks": result.total_risks,
        "high_risks": result.high_risks,
        "medium_risks": result.medium_risks,
        "low_risks": result.low_risks,
        "traffic_light": result.traffic_light_summary,
        "average_inherent_risk": result.average_inherent_risk,
        "average_residual_risk": result.average_residual_risk,
        "risk_reduction": result.risk_reduction_percentage,
        "critical_findings_count": len(result.critical_findings),
    }
