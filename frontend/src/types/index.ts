// Tipos de usuario y autenticación
export interface User {
  id: string
  email: string
  role: UserRole
  company_id: string
  created_at: string
  last_login?: string
}

export type UserRole = 'ADMIN' | 'DPD' | 'EMPRESA_ADMIN' | 'EMPRESA_USER' | 'CONSULTOR'

export interface AuthTokens {
  access_token: string
  refresh_token: string
  token_type: string
  expires_in: number
}

// Tipos de compañía
export interface Company {
  id: string
  name: string
  ruc: string
  legal_representative: string
  dpd_name?: string
  is_active: boolean
  created_at: string
  users_count?: number
  dpd_registered?: boolean
  rat_status?: string
}

// Tipos de Gap Analysis
export interface GapAnalysis {
  analysis_id: string
  company_id: string
  overall_score: number
  overall_level: ComplianceLevel
  total_obligations: number
  compliant_count: number
  partial_count: number
  non_compliant_count: number
  estimated_penalty_risk: number
  estimated_penalty_max: number
  compliance_trajectory: string
  critical_findings: string[]
  priority_actions: string[]
  recommendations: string[]
  next_review_date: string
  analyzed_at: string
}

export type ComplianceLevel = 'excellent' | 'good' | 'fair' | 'poor' | 'critical'

export interface GapAnalysisRequest {
  company_name: string
  company_type: string
  employee_count: number
  data_subjects_count: number
  annual_revenue: number
  processing_activities: string[]
  policies: string[]
  processes: string[]
  documentation: Record<string, boolean>
  general_compliance_score: number
  // Obligaciones específicas
  dpd_registered: boolean
  rat_completed: boolean
  privacy_policy_exists: boolean
  consent_mechanism_exists: boolean
  security_measures_exists: boolean
  data_encryption_enabled: boolean
  breach_notification_procedure: boolean
  dpia_completed: boolean
  cookie_consent_banner: boolean
  minor_consent_verification: boolean
  data_portability_process: boolean
  arco_process_implemented: boolean
  international_transfer_agreements: boolean
}

// Tipos de ARCO
export interface ARCODetail {
  request_id: string
  company_id: string
  status: ARCOStatus
  rights_requested: ARCORight[]
  category: string
  priority: ARCOPriority
  submission_date: string
  response_deadline: string
  titular: ARCOTitular
  days_remaining: number
}

export type ARCOStatus = 'pending' | 'in_review' | 'additional_info_required' | 'approved' | 'partially_approved' | 'denied' | 'completed' | 'expired'

export type ARCORight = 'access' | 'rectification' | 'cancellation' | 'opposition' | 'portability' | 'deletion'

export type ARCOPriority = 'standard' | 'urgent' | 'complaint'

export interface ARCOTitular {
  name: string
  email: string
  document_type: string
  document_number: string
  phone?: string
}

// Tipos de RAT
export interface RATRegistry {
  registry_id: string
  company_id: string
  company_name: string
  ruc: string
  activities_count: number
  total_subjects_affected: number
  total_data_categories: number
  has_international_transfers: boolean
  sensitive_data_processing: boolean
  status: 'draft' | 'published' | 'archived'
  created_at: string
  valid_until: string
}

export interface TreatmentActivity {
  activity_id: string
  name: string
  description: string
  purposes: string[]
  data_categories: string[]
  data_subjects: string[]
  legal_basis: string
  retention_period: string
  transfer_type: string
  third_parties: string[]
  security_measures: string[]
  is_sensitive_data: boolean
  dpia_required: boolean
}

// Tipos de Notificaciones
export interface Notification {
  id: string
  type: 'info' | 'warning' | 'error' | 'success'
  title: string
  message: string
  priority: 'low' | 'normal' | 'high' | 'urgent'
  read: boolean
  created_at: string
  action_url?: string
}

export interface NotificationPreferences {
  email_enabled: boolean
  gap_analysis_alerts: boolean
  arco_alerts: boolean
  dpd_reminders: boolean
  breach_alerts: boolean
  weekly_reports: boolean
  monthly_reports: boolean
  critical_only: boolean
}

// Tipos de respuesta API
export interface ApiResponse<T> {
  success: boolean
  data?: T
  error?: string
  message?: string
}

export interface PaginatedResponse<T> {
  data: T[]
  total: number
  page: number
  per_page: number
}

// Tipos de estadísticas
export interface DashboardStats {
  compliance_score: number
  compliance_level: ComplianceLevel
  pending_tasks: number
  upcoming_deadlines: number
  active_arco_requests: number
  risk_level: 'low' | 'medium' | 'high'
  last_analysis_date?: string
}

export interface RiskMatrix {
  total_risks: number
  high_risks: number
  medium_risks: number
  low_risks: number
  traffic_light: {
    red: number
    orange: number
    yellow: number
    green: number
  }
  average_inherent_risk: number
  average_residual_risk: number
  risk_reduction_percentage: number
}
