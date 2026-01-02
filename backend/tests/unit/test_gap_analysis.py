"""
Unit Tests for Gap Analysis Module.

Tests gap assessment, risk calculation, and compliance scoring.

Author: Ecuador Data Guard Team
Version: 1.0.0
"""

import pytest
from unittest.mock import MagicMock, AsyncMock, patch
from datetime import datetime, timedelta


class TestGapAssessor:
    """Test cases for GapAssessor class."""
    
    @pytest.fixture
    def assessor(self, mock_company_data):
        """Create a GapAssessor instance for testing."""
        from modules.gap_analysis import GapAssessor
        return GapAssessor(company_id="test-company")
    
    @pytest.mark.asyncio
    async def test_evaluate_company_returns_result(self, assessor, mock_company_data):
        """Test that evaluate_company returns a valid result."""
        with patch.object(assessor, '_evaluate_obligation') as mock_eval:
            from modules.gap_analysis import (
                ObligationEvaluation, ComplianceStatus, ObligationCategory, RiskLevel
            )
            mock_eval.return_value = ObligationEvaluation(
                obligation_id="DPD_REGISTRADO",
                obligation_name="Test Obligation",
                category=ObligationCategory.DELEGADO_DPD,
                risk_level=RiskLevel.CRITICO,
                status=ComplianceStatus.COMPLIANT,
                compliance_score=1.0,
                evidence_provided=[],
                gaps_found=[],
                recommendations=[],
            )
            
            result = await assessor.evaluate_company(company_data=mock_company_data)
            
            assert result is not None
            assert result.company_id == "test-company"
            assert hasattr(result, 'overall_score')
            assert hasattr(result, 'overall_level')
    
    @pytest.mark.asyncio
    async def test_calculate_overall_level_excellent(self):
        """Test overall level calculation for excellent compliance."""
        from modules.gap_analysis import GapAssessor, OverallComplianceLevel
        
        assessor = GapAssessor(company_id="test")
        level = assessor._calculate_overall_level(0.95)
        
        assert level == OverallComplianceLevel.EXCELLENT
    
    @pytest.mark.asyncio
    async def test_calculate_overall_level_good(self):
        """Test overall level calculation for good compliance."""
        from modules.gap_analysis import GapAssessor, OverallComplianceLevel
        
        assessor = GapAssessor(company_id="test")
        level = assessor._calculate_overall_level(0.75)
        
        assert level == OverallComplianceLevel.GOOD
    
    @pytest.mark.asyncio
    async def test_calculate_overall_level_fair(self):
        """Test overall level calculation for fair compliance."""
        from modules.gap_analysis import GapAssessor, OverallComplianceLevel
        
        assessor = GapAssessor(company_id="test")
        level = assessor._calculate_overall_level(0.55)
        
        assert level == OverallComplianceLevel.FAIR
    
    @pytest.mark.asyncio
    async def test_calculate_overall_level_poor(self):
        """Test overall level calculation for poor compliance."""
        from modules.gap_analysis import GapAssessor, OverallComplianceLevel
        
        assessor = GapAssessor(company_id="test")
        level = assessor._calculate_overall_level(0.35)
        
        assert level == OverallComplianceLevel.POOR
    
    @pytest.mark.asyncio
    async def test_calculate_overall_level_critical(self):
        """Test overall level calculation for critical compliance."""
        from modules.gap_analysis import GapAssessor, OverallComplianceLevel
        
        assessor = GapAssessor(company_id="test")
        level = assessor._calculate_overall_level(0.15)
        
        assert level == OverallComplianceLevel.CRITICAL
    
    @pytest.mark.asyncio
    async def test_calculate_penalty_risk(self, assessor):
        """Test penalty risk calculation."""
        from modules.gap_analysis import (
            ObligationEvaluation, ComplianceStatus, ObligationCategory, RiskLevel
        )
        
        evaluations = [
            ObligationEvaluation(
                obligation_id="DPD_REGISTRADO",
                obligation_name="Test Obligation",
                category=ObligationCategory.DELEGADO_DPD,
                risk_level=RiskLevel.CRITICO,
                status=ComplianceStatus.NON_COMPLIANT,
                compliance_score=0.2,
                evidence_provided=[],
                gaps_found=["Missing DPD"],
                recommendations=["Register DPD"],
                penalty_amount=10000.0,
            ),
        ]
        
        risk, maximum = assessor._calculate_penalty_risk(evaluations)
        
        assert risk > 0
        assert maximum > 0
    
    @pytest.mark.asyncio
    async def test_assess_compliance_compliant(self, assessor):
        """Test compliance assessment for compliant obligation."""
        from modules.gap_analysis import Obligation, ComplianceStatus, ObligationCategory, RiskLevel
        from modules.gap_analysis.obligations import OBLIGACIONES_LOPDP
        
        obligation = OBLIGACIONES_LOPDP["DPD_REGISTRADO"]
        evidence = ["certificado_dpd", "acta_designacion"]
        
        status, score = assessor._assess_compliance(obligation, evidence, {})
        
        assert status == ComplianceStatus.COMPLIANT
        assert score >= 0.9
    
    @pytest.mark.asyncio
    async def test_assess_compliance_partial(self, assessor):
        """Test compliance assessment for partial compliance."""
        from modules.gap_analysis import Obligation, ComplianceStatus, ObligationCategory, RiskLevel
        from modules.gap_analysis.obligations import OBLIGACIONES_LOPDP
        
        obligation = OBLIGACIONES_LOPDP["DPD_REGISTRADO"]
        evidence = ["certificado_dpd"]  # Missing some evidence
        
        status, score = assessor._assess_compliance(obligation, evidence, {})
        
        assert status in [ComplianceStatus.PARTIAL, ComplianceStatus.NON_COMPLIANT]
        assert score < 0.9


class TestRiskMatrixGenerator:
    """Test cases for RiskMatrixGenerator class."""
    
    @pytest.fixture
    def generator(self):
        """Create a RiskMatrixGenerator instance for testing."""
        from modules.gap_analysis import RiskMatrixGenerator
        return RiskMatrixGenerator(company_id="test-company")
    
    def test_generate_matrix_structure(self, generator):
        """Test that generated matrix has correct structure."""
        result = generator.generate_matrix()
        
        assert result is not None
        assert len(result.matrix) == 5  # 5x5 matrix
        for row in result.matrix:
            assert len(row) == 5
    
    def test_risk_score_calculation(self, generator):
        """Test risk score calculation."""
        cell = generator.get_cell_at(
            matrix=result.matrix,
            probability=RiskProbability.PROBABLE,
            impact=RiskImpact.MAYOR,
        )
        
        assert cell is not None
        assert cell.risk_score == 16  # 4 * 4
    
    def test_risk_level_determination(self, generator):
        """Test risk level determination."""
        # CRITICAL risk (20-25)
        level, color, action, priority = generator._calculate_risk_level(22)
        assert level == "CRITICO"
        
        # ALTO risk (15-19)
        level, color, action, priority = generator._calculate_risk_level(17)
        assert level == "ALTO"
        
        # MEDIO risk (10-14)
        level, color, action, priority = generator._calculate_risk_level(12)
        assert level == "MEDIO"
        
        # BAJO risk (5-9)
        level, color, action, priority = generator._calculate_risk_level(7)
        assert level == "BAJO"
        
        # MINIMO risk (1-4)
        level, color, action, priority = generator._calculate_risk_level(3)
        assert level == "MINIMO"
    
    def test_traffic_light_summary(self, generator, gap_analysis_result):
        """Test traffic light summary calculation."""
        result = generator.generate_matrix(gap_analysis_result=gap_analysis_result)
        
        assert "red" in result.traffic_light_summary
        assert "yellow" in result.traffic_light_summary
        assert "green" in result.traffic_light_summary


class TestMultasCalculator:
    """Test cases for MultasCalculator class."""
    
    @pytest.fixture
    def calculator(self):
        """Create a MultasCalculator instance for testing."""
        from modules.gap_analysis import MultasCalculator
        return MultasCalculator(
            company_id="test-company",
            annual_revenue=1000000.0,
        )
    
    def test_1_percent_limit(self, calculator):
        """Test that 1% limit is correctly calculated."""
        assert calculator.max_penalty_1_percent == 10000.0  # 1% of 1M
    
    def test_calculate_single_violation_penalty_critical(self, calculator):
        """Test penalty calculation for critical violation."""
        penalty = calculator.calculate_single_violation_penalty(
            obligation_id="DPD_REGISTRADO",
            compliance_score=0.0,
        )
        
        assert penalty is not None
        assert penalty > 0
    
    def test_estimate_penalty_risk(self, calculator, mock_gap_analysis_result):
        """Test penalty risk estimation."""
        result = calculator.estimate_penalty_risk(
            gap_analysis_result={
                "non_compliant": ["DPD_REGISTRADO", "RAT_COMPLETO"],
            }
        )
        
        assert result is not None
        assert "estimated_penalty" in result
        assert "risk_level" in result
    
    def test_penalty_respects_1_percent_limit(self, calculator):
        """Test that calculated penalties don't exceed 1% limit."""
        # Calculate penalties for multiple violations
        violations = [
            {
                "obligation_id": "DPD_REGISTRADO",
                "severity": "CRITICA",
                "days_in_violation": 180,
                "data_subjects_affected": 500,
                "sensitive_data": True,
                "recidivism": True,
            }
        ]
        
        result = calculator.calculate_penalties(violations=violations)
        
        assert result.capped_penalty <= calculator.max_penalty_1_percent


class TestObligationsCatalog:
    """Test the LOPDP obligations catalog."""
    
    def test_all_obligations_defined(self):
        """Test that all obligations are defined."""
        from modules.gap_analysis.obligations import OBLIGACIONES_LOPDP
        
        expected_obligations = [
            "DPD_REGISTRADO",
            "RAT_COMPLETO",
            "POLITICA_PRIVACIDAD",
            "CONSENTIMIENTO_VERIFICABLE",
            "ARCO_15_DIAS",
            "PORTABILIDAD_DATOS",
            "MEDIDAS_SEGURIDAD",
            "ENCRIPTACION_DATOS",
            "NOTIFICACION_BRECHAS",
            "EVALUACION_IMPACTO",
            "TRANSFERENCIAS_LEGALES",
            "COOKIES_CONSENTIMIENTO",
            "MENORES_CONSENTIMIENTO",
            "AVISO_INFORMACION",
        ]
        
        for obs_id in expected_obligations:
            assert obs_id in OBLIGACIONES_LOPDP, f"Obligation {obs_id} not defined"
    
    def test_critical_obligations(self):
        """Test that critical obligations have correct risk level."""
        from modules.gap_analysis.obligations import OBLIGACIONES_LOPDP
        from modules.gap_analysis import RiskLevel
        
        critical_obligations = [
            "DPD_REGISTRADO",
            "RAT_COMPLETO",
            "ARCO_15_DIAS",
            "NOTIFICACION_BRECHAS",
        ]
        
        for obs_id in critical_obligations:
            obligation = OBLIGACIONES_LOPDP[obs_id]
            assert obligation.riesgo == RiskLevel.CRITICO, \
                f"Obligation {obs_id} should be CRITICO"
    
    def test_obligations_have_articles(self):
        """Test that all obligations have article references."""
        from modules.gap_analysis.obligations import OBLIGACIONES_LOPDP
        
        for obs_id, obligation in OBLIGACIONES_LOPDP.items():
            assert obligation.articulo is not None
            assert "Art." in obligation.articulo
    
    def test_get_obligation_by_id(self):
        """Test getting obligation by ID."""
        from modules.gap_analysis import get_obligation_by_id
        
        obligation = get_obligation_by_id("DPD_REGISTRADO")
        
        assert obligation is not None
        assert obligation.obligation_id == "DPD_REGISTRADO"
    
    def test_get_obligations_by_category(self):
        """Test getting obligations by category."""
        from modules.gap_analysis import get_obligations_by_category
        from modules.gap_analysis import ObligationCategory
        
        obligations = get_obligations_by_category(
            ObligationCategory.DELEGADO_DPD
        )
        
        assert len(obligations) > 0
        for obs in obligations:
            assert obs.categoria == ObligationCategory.DELEGADO_DPD
    
    def test_obligations_summary(self):
        """Test obligations summary generation."""
        from modules.gap_analysis import get_obligations_summary
        
        summary = get_obligations_summary()
        
        assert "by_category" in summary
        assert "by_risk" in summary
        assert "DELEGADO_DPD" in summary["by_category"]
