'use client'

import { useState } from 'react'
import {
  Shield,
  CheckCircle,
  AlertTriangle,
  XCircle,
  ChevronDown,
  ChevronUp,
  FileText,
  Download,
  RefreshCw,
} from 'lucide-react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { Label } from '@/components/ui/Label'
import { Badge } from '@/components/ui/Badge'
import { Progress } from '@/components/ui/Progress'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/Alert'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/Select'

// Datos de ejemplo
const OBLIGATIONS = [
  { id: 'DPD_REGISTRADO', name: 'Registro DPD', category: 'Delegado DPD', risk: 'CRITICO', required: true },
  { id: 'RAT_COMPLETO', name: 'Registro RAT', category: 'Documentación', risk: 'CRITICO', required: true },
  { id: 'POLITICA_PRIVACIDAD', name: 'Política de Privacidad', category: 'Gobierno de Datos', risk: 'ALTO', required: true },
  { id: 'CONSENTIMIENTO_VERIFICABLE', name: 'Consentimiento Verificable', category: 'Derechos Titulares', risk: 'ALTO', required: true },
  { id: 'ARCO_15_DIAS', name: 'Respuesta ARCO 15 días', category: 'Derechos Titulares', risk: 'CRITICO', required: true },
  { id: 'MEDIDAS_SEGURIDAD', name: 'Medidas de Seguridad', category: 'Seguridad', risk: 'ALTO', required: true },
  { id: 'ENCRIPTACION_DATOS', name: 'Encriptación de Datos', category: 'Seguridad', risk: 'ALTO', required: false },
  { id: 'NOTIFICACION_BRECHAS', name: 'Notificación Brechas 72h', category: 'Notificaciones', risk: 'CRITICO', required: true },
  { id: 'EVALUACION_IMPACTO', name: 'Evaluación de Impacto', category: 'Gobierno de Datos', risk: 'ALTO', required: false },
  { id: 'TRANSFERENCIAS_LEGALES', name: 'Transferencias Internacionales', category: 'Transferencias', risk: 'ALTO', required: false },
  { id: 'COOKIES_CONSENTIMIENTO', name: 'Consentimiento Cookies', category: 'Derechos Titulares', risk: 'MEDIO', required: false },
  { id: 'MENORES_CONSENTIMIENTO', name: 'Consentimiento Menores', category: 'Derechos Titulares', risk: 'ALTO', required: false },
  { id: 'AVISO_INFORMACION', name: 'Aviso de Información', category: 'Derechos Titulares', risk: 'MEDIO', required: true },
  { id: 'PORTABILIDAD_DATOS', name: 'Portabilidad de Datos', category: 'Derechos Titulares', risk: 'MEDIO', required: false },
]

export default function GapAnalysisPage() {
  const [expandedCategory, setExpandedCategory] = useState<string | null>('all')
  const [companyData, setCompanyData] = useState({
    company_name: '',
    company_type: 'PYME',
    employee_count: 0,
    data_subjects_count: 0,
    annual_revenue: 1000000,
    dpd_registered: false,
    rat_completed: false,
    privacy_policy_exists: false,
    consent_mechanism_exists: false,
    security_measures_exists: false,
    data_encryption_enabled: false,
    breach_notification_procedure: false,
    dpia_completed: false,
    cookie_consent_banner: false,
    minor_consent_verification: false,
    data_portability_process: false,
    arco_process_implemented: false,
    international_transfer_agreements: false,
  })

  const [analysisResult, setAnalysisResult] = useState<null | {
    score: number
    level: string
    compliant: number
    partial: number
    non_compliant: number
    estimated_penalty: number
    trajectory: string
  }>(null)

  const [loading, setLoading] = useState(false)

  // Group obligations by category
  const obligationsByCategory = OBLIGATIONS.reduce((acc, obs) => {
    if (!acc[obs.category]) {
      acc[obs.category] = []
    }
    acc[obs.category].push(obs)
    return acc
  }, {} as Record<string, typeof OBLIGATIONS>)

  const handleAnalyze = async () => {
    setLoading(true)
    // Simular análisis
    await new Promise((resolve) => setTimeout(resolve, 2000))
    
    const compliant = Object.entries(companyData).filter(([key, value]) => {
      if (key.includes('_exists') || key.includes('_enabled') || key.includes('_completed') || key.includes('_implemented') || key.includes('_registered')) {
        return value === true
      }
      return false
    }).length

    const total = OBLIGATIONS.filter(o => o.required).length
    const score = compliant / total
    
    setAnalysisResult({
      score,
      level: score >= 0.9 ? 'excellent' : score >= 0.7 ? 'good' : score >= 0.5 ? 'fair' : score >= 0.25 ? 'poor' : 'critical',
      compliant: compliant,
      partial: Math.floor((total - compliant) * 0.3),
      non_compliant: total - compliant - Math.floor((total - compliant) * 0.3),
      estimated_penalty: (1 - score) * 10000,
      trajectory: score > 0.7 ? 'MEJORANDO' : 'CRÍTICA',
    })
    setLoading(false)
  }

  const getRiskBadgeColor = (risk: string) => {
    switch (risk) {
      case 'CRITICO': return 'bg-red-100 text-red-800 border-red-200'
      case 'ALTO': return 'bg-orange-100 text-orange-800 border-orange-200'
      case 'MEDIO': return 'bg-yellow-100 text-yellow-800 border-yellow-200'
      default: return 'bg-blue-100 text-blue-800 border-blue-200'
    }
  }

  const getStatusIcon = (status: boolean) => {
    if (status) return <CheckCircle className="h-5 w-5 text-green-500" />
    return <XCircle className="h-5 w-5 text-red-500" />
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-slate-900">Diagnóstico de Cumplimiento LOPDP</h1>
          <p className="text-muted-foreground mt-1">
            Evalúa el nivel de cumplimiento de tu empresa con la normativa de protección de datos
          </p>
        </div>
        <div className="flex gap-2">
          {analysisResult && (
            <Button variant="outline">
              <Download className="mr-2 h-4 w-4" />
              Descargar Reporte
            </Button>
          )}
        </div>
      </div>

      {/* Analysis Form */}
      <Card>
        <CardHeader>
          <CardTitle>Información de la Empresa</CardTitle>
          <CardDescription>
            Completa los datos de tu empresa para realizar el diagnóstico
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid gap-6 md:grid-cols-2">
            <div className="space-y-2">
              <Label htmlFor="company_name">Nombre de la Empresa</Label>
              <Input
                id="company_name"
                placeholder="Mi Empresa S.A."
                value={companyData.company_name}
                onChange={(e) => setCompanyData({ ...companyData, company_name: e.target.value })}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="company_type">Tipo de Empresa</Label>
              <Select
                value={companyData.company_type}
                onValueChange={(value) => setCompanyData({ ...companyData, company_type: value })}
              >
                <SelectTrigger>
                  <SelectValue placeholder="Seleccionar tipo" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="PYME">PYME</SelectItem>
                  <SelectItem value="GRAN_EMPRESA">Gran Empresa</SelectItem>
                  <SelectItem value="STARTUP">Startup</SelectItem>
                  <SelectItem value="GOBIERNO">Gobierno</SelectItem>
                  <SelectItem value="ONG">ONG</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div className="space-y-2">
              <Label htmlFor="employee_count">Número de Empleados</Label>
              <Input
                id="employee_count"
                type="number"
                value={companyData.employee_count}
                onChange={(e) => setCompanyData({ ...companyData, employee_count: parseInt(e.target.value) || 0 })}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="data_subjects_count">Sujetos de Datos</Label>
              <Input
                id="data_subjects_count"
                type="number"
                value={companyData.data_subjects_count}
                onChange={(e) => setCompanyData({ ...companyData, data_subjects_count: parseInt(e.target.value) || 0 })}
              />
            </div>
          </div>

          {/* Obligations Checklist */}
          <div className="mt-8">
            <h3 className="text-lg font-semibold mb-4">Evaluación de Obligaciones</h3>
            
            {Object.entries(obligationsByCategory).map(([category, obligations]) => (
              <div key={category} className="border rounded-lg mb-4">
                <button
                  className="w-full flex items-center justify-between p-4 bg-slate-50"
                  onClick={() => setExpandedCategory(expandedCategory === category ? null : category)}
                >
                  <span className="font-medium">{category}</span>
                  {expandedCategory === category ? (
                    <ChevronUp className="h-5 w-5" />
                  ) : (
                    <ChevronDown className="h-5 w-5" />
                  )}
                </button>
                
                {expandedCategory === category && (
                  <div className="p-4 space-y-3">
                    {obligations.map((obs) => (
                      <div key={obs.id} className="flex items-center justify-between py-2 border-b last:border-0">
                        <div className="flex items-center gap-3">
                          {getStatusIcon(companyData[obs.id as keyof typeof companyData] as boolean)}
                          <div>
                            <span className="font-medium">{obs.name}</span>
                            <Badge className={`ml-2 ${getRiskBadgeColor(obs.risk)}`}>
                              {obs.risk}
                            </Badge>
                          </div>
                        </div>
                        <input
                          type="checkbox"
                          checked={companyData[obs.id as keyof typeof companyData] as boolean}
                          onChange={(e) => setCompanyData({ ...companyData, [obs.id]: e.target.checked })}
                          className="h-5 w-5 rounded"
                        />
                      </div>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>

          <div className="mt-6">
            <Button onClick={handleAnalyze} disabled={loading} className="w-full">
              {loading ? (
                <>
                  <RefreshCw className="mr-2 h-4 w-4 animate-spin" />
                  Analizando...
                </>
              ) : (
                <>
                  <Shield className="mr-2 h-4 w-4" />
                  Realizar Diagnóstico de Cumplimiento
                </>
              )}
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Results */}
      {analysisResult && (
        <div className="grid gap-6 md:grid-cols-2">
          {/* Score Card */}
          <Card>
            <CardHeader>
              <CardTitle>Resultados del Diagnóstico</CardTitle>
              <CardDescription>
                Nivel de cumplimiento LOPDP
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="text-center py-8">
                <div className="text-6xl font-bold text-emerald-500 mb-2">
                  {Math.round(analysisResult.score * 100)}%
                </div>
                <Badge className={`text-lg px-4 py-1 ${
                  analysisResult.level === 'excellent' ? 'bg-green-100 text-green-800' :
                  analysisResult.level === 'good' ? 'bg-blue-100 text-blue-800' :
                  analysisResult.level === 'fair' ? 'bg-yellow-100 text-yellow-800' :
                  'bg-red-100 text-red-800'
                }`}>
                  {analysisResult.level.toUpperCase()}
                </Badge>
              </div>
              <div className="grid grid-cols-3 gap-4 mt-6">
                <div className="text-center">
                  <div className="text-2xl font-bold text-green-600">{analysisResult.compliant}</div>
                  <div className="text-sm text-muted-foreground">Cumplidas</div>
                </div>
                <div className="text-center">
                  <div className="text-2xl font-bold text-yellow-600">{analysisResult.partial}</div>
                  <div className="text-sm text-muted-foreground">Parciales</div>
                </div>
                <div className="text-center">
                  <div className="text-2xl font-bold text-red-600">{analysisResult.non_compliant}</div>
                  <div className="text-sm text-muted-foreground">No Cumplidas</div>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Risk & Penalty Card */}
          <Card>
            <CardHeader>
              <CardTitle>Riesgo y Sanciones</CardTitle>
              <CardDescription>
                Evaluación de riesgos y multas potenciales
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <Alert variant={analysisResult.level === 'critical' ? 'destructive' : 'default'}>
                  <AlertTriangle className="h-4 w-4" />
                  <AlertTitle>
                    {analysisResult.level === 'critical' ? 'Riesgo Crítico' : 'Estado de Riesgo'}
                  </AlertTitle>
                  <AlertDescription>
                    {analysisResult.trajectory === 'MEJORANDO'
                      ? 'Tu empresa está mejorando su cumplimiento. Continúa con las acciones recomendadas.'
                      : 'Tu empresa requiere atención inmediata para alcanzar el cumplimiento.'}
                  </AlertDescription>
                </Alert>

                <div className="p-4 bg-slate-50 rounded-lg">
                  <div className="text-sm text-muted-foreground mb-1">Riesgo de Multa Estimado</div>
                  <div className="text-3xl font-bold text-red-600">
                    ${analysisResult.estimated_penalty.toLocaleString()}
                  </div>
                  <div className="text-xs text-muted-foreground mt-1">
                    Hasta 1% del volumen de negocio anual
                  </div>
                </div>

                <div className="p-4 bg-blue-50 rounded-lg">
                  <div className="text-sm text-blue-700 mb-1">Recomendación Principal</div>
                  <p className="text-sm text-blue-800">
                    {analysisResult.level === 'critical'
                      ? 'Priorizar el registro del DPD y completar el RAT antes del 31/12/2025.'
                      : analysisResult.level === 'fair'
                      ? 'Implementar medidas de seguridad y políticas de privacidad.'
                      : 'Mantener y mejorar los procesos actuales de cumplimiento.'}
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  )
}
