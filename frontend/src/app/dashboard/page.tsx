'use client'

import { useEffect, useState } from 'react'
import Link from 'next/link'
import {
  Shield,
  FileSearch,
  AlertTriangle,
  CheckCircle,
  TrendingUp,
  Clock,
  ArrowRight,
  BarChart3,
  FileText,
  Users,
} from 'lucide-react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Badge } from '@/components/ui/Badge'
import { Progress } from '@/components/ui/Progress'
import { useAuthStore } from '@/store/authStore'
import { useNotificationStore } from '@/store/notificationStore'
import { formatDate, getRiskBadgeColor } from '@/lib/utils'

// Dummy data for demonstration
const mockStats = {
  compliance_score: 0.72,
  compliance_level: 'good' as const,
  pending_tasks: 5,
  upcoming_deadlines: 3,
  active_arco_requests: 2,
  risk_level: 'medium' as const,
  last_analysis_date: new Date().toISOString(),
}

const mockRecentAnalyses = [
  {
    id: '1',
    date: new Date().toISOString(),
    score: 0.72,
    level: 'good',
    critical_gaps: 3,
  },
  {
    id: '2',
    date: new Date(Date.now() - 7 * 24 * 60 * 60 * 1000).toISOString(),
    score: 0.65,
    level: 'fair',
    critical_gaps: 5,
  },
]

const mockUpcomingDeadlines = [
  { title: 'Registro DPD', date: '2025-12-31', daysRemaining: 363, priority: 'high' },
  { title: 'Renovación RAT', date: '2025-06-15', daysRemaining: 165, priority: 'medium' },
  { title: 'Respuesta ARCO', date: '2025-01-20', daysRemaining: 8, priority: 'high' },
]

const mockPendingARCO = [
  { id: '1', type: 'access', status: 'pending', submitted: '2025-01-05', daysRemaining: 10 },
  { id: '2', type: 'rectification', status: 'in_review', submitted: '2025-01-03', daysRemaining: 12 },
]

export default function DashboardPage() {
  const { user } = useAuthStore()
  const stats = mockStats

  const complianceColor = {
    excellent: 'text-green-600',
    good: 'text-blue-600',
    fair: 'text-yellow-600',
    poor: 'text-orange-600',
    critical: 'text-red-600',
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-slate-900">
          Bienvenido, {user?.email?.split('@')[0] || 'Usuario'}
        </h1>
        <p className="text-muted-foreground mt-1">
          Aquí está el estado de cumplimiento LOPDP de tu empresa
        </p>
      </div>

      {/* Stats Cards */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium">Score de Cumplimiento</CardTitle>
            <Shield className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold">{Math.round(stats.compliance_score * 100)}%</div>
            <Progress value={stats.compliance_score * 100} className="mt-2" />
            <p className={`text-xs mt-1 ${complianceColor[stats.compliance_level]}`}>
              {stats.compliance_level.toUpperCase()}
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium">Tareas Pendientes</CardTitle>
            <FileText className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold">{stats.pending_tasks}</div>
            <p className="text-xs text-muted-foreground mt-1">
              Acciones requeridas
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium">Solicitudes ARCO</CardTitle>
            <Users className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold">{stats.active_arco_requests}</div>
            <p className="text-xs text-muted-foreground mt-1">
              Pendientes de respuesta
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium">Plazos Próximos</CardTitle>
            <Clock className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold">{stats.upcoming_deadlines}</div>
            <p className="text-xs text-muted-foreground mt-1">
              En los próximos 30 días
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Main Content Grid */}
      <div className="grid gap-6 lg:grid-cols-2">
        {/* Quick Actions */}
        <Card>
          <CardHeader>
            <CardTitle>Acciones Rápidas</CardTitle>
            <CardDescription>
              Realiza las tareas más comunes de cumplimiento
            </CardDescription>
          </CardHeader>
          <CardContent className="grid gap-4">
            <Link href="/dashboard/gap-analysis">
              <Button variant="outline" className="w-full justify-start h-auto py-4 px-4">
                <FileSearch className="mr-3 h-5 w-5 text-emerald-500" />
                <div className="text-left">
                  <div className="font-medium">Nuevo Diagnóstico</div>
                  <div className="text-sm text-muted-foreground">
                    Evalúa el cumplimiento LOPDP de tu empresa
                  </div>
                </div>
              </Button>
            </Link>
            <Link href="/dashboard/arco">
              <Button variant="outline" className="w-full justify-start h-auto py-4 px-4">
                <Shield className="mr-3 h-5 w-5 text-blue-500" />
                <div className="text-left">
                  <div className="font-medium">Gestionar ARCO</div>
                  <div className="text-sm text-muted-foreground">
                    Atiende solicitudes de derechos ARCO-PAL
                  </div>
                </div>
              </Button>
            </Link>
            <Link href="/dashboard/rat">
              <Button variant="outline" className="w-full justify-start h-auto py-4 px-4">
                <FileText className="mr-3 h-5 w-5 text-purple-500" />
                <div className="text-left">
                  <div className="font-medium">Registros RAT</div>
                  <div className="text-sm text-muted-foreground">
                    Gestiona el Registro de Actividades de Tratamiento
                  </div>
                </div>
              </Button>
            </Link>
          </CardContent>
        </Card>

        {/* Upcoming Deadlines */}
        <Card>
          <CardHeader>
            <CardTitle>Plazos Próximos</CardTitle>
            <CardDescription>
              Fechas límite importantes para el cumplimiento
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {mockUpcomingDeadlines.map((deadline, index) => (
                <div
                  key={index}
                  className="flex items-center justify-between p-3 rounded-lg bg-slate-50"
                >
                  <div className="flex items-center gap-3">
                    <AlertTriangle
                      className={`h-5 w-5 ${
                        deadline.priority === 'high'
                          ? 'text-red-500'
                          : 'text-yellow-500'
                      }`}
                    />
                    <div>
                      <div className="font-medium">{deadline.title}</div>
                      <div className="text-sm text-muted-foreground">
                        {formatDate(deadline.date)}
                      </div>
                    </div>
                  </div>
                  <Badge
                    className={
                      deadline.daysRemaining <= 10
                        ? 'bg-red-100 text-red-800'
                        : deadline.daysRemaining <= 30
                        ? 'bg-yellow-100 text-yellow-800'
                        : 'bg-blue-100 text-blue-800'
                    }
                  >
                    {deadline.daysRemaining} días
                  </Badge>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Recent Analyses */}
      <Card>
        <CardHeader className="flex flex-row items-center justify-between">
          <div>
            <CardTitle>Análisis Recientes</CardTitle>
            <CardDescription>
              Historial de diagnósticos de cumplimiento
            </CardDescription>
          </div>
          <Link href="/dashboard/gap-analysis">
            <Button variant="outline" size="sm">
              Ver todos
              <ArrowRight className="ml-2 h-4 w-4" />
            </Button>
          </Link>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {mockRecentAnalyses.map((analysis) => (
              <div
                key={analysis.id}
                className="flex items-center justify-between p-4 border rounded-lg"
              >
                <div className="flex items-center gap-4">
                  <div className="h-12 w-12 rounded-full bg-slate-100 flex items-center justify-center">
                    <BarChart3 className="h-6 w-6 text-slate-500" />
                  </div>
                  <div>
                    <div className="font-medium">
                      Diagnóstico del {formatDate(analysis.date)}
                    </div>
                    <div className="text-sm text-muted-foreground">
                      {analysis.critical_gaps} brechas críticas identificadas
                    </div>
                  </div>
                </div>
                <div className="flex items-center gap-4">
                  <div className="text-right">
                    <div className="text-2xl font-bold">
                      {Math.round(analysis.score * 100)}%
                    </div>
                    <Badge className={getRiskBadgeColor(analysis.level.toUpperCase())}>
                      {analysis.level.toUpperCase()}
                    </Badge>
                  </div>
                  <Link href={`/dashboard/gap-analysis/${analysis.id}`}>
                    <Button variant="ghost" size="sm">
                      Ver detalle
                    </Button>
                  </Link>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Pending ARCO */}
      <Card>
        <CardHeader className="flex flex-row items-center justify-between">
          <div>
            <CardTitle>Solicitudes ARCO Pendientes</CardTitle>
            <CardDescription>
              Solicitudes de derechos de titulares esperando respuesta
            </CardDescription>
          </div>
          <Link href="/dashboard/arco">
            <Button variant="outline" size="sm">
              Ver todas
              <ArrowRight className="ml-2 h-4 w-4" />
            </Button>
          </Link>
        </CardHeader>
        <CardContent>
          {mockPendingARCO.length > 0 ? (
            <div className="space-y-4">
              {mockPendingARCO.map((request) => (
                <div
                  key={request.id}
                  className="flex items-center justify-between p-4 border rounded-lg"
                >
                  <div className="flex items-center gap-4">
                    <div className="h-10 w-10 rounded-full bg-blue-100 flex items-center justify-center">
                      <Shield className="h-5 w-5 text-blue-500" />
                    </div>
                    <div>
                      <div className="font-medium capitalize">
                        {request.type} - Solicitud #{request.id}
                      </div>
                      <div className="text-sm text-muted-foreground">
                        Presentada el {formatDate(request.submitted)}
                      </div>
                    </div>
                  </div>
                  <div className="flex items-center gap-4">
                    <Badge
                      className={
                        request.daysRemaining <= 5
                          ? 'bg-red-100 text-red-800'
                          : 'bg-yellow-100 text-yellow-800'
                      }
                    >
                      {request.daysRemaining} días restantes
                    </Badge>
                    <Link href={`/dashboard/arco/${request.id}`}>
                      <Button variant="outline" size="sm">
                        Responder
                      </Button>
                    </Link>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center py-8 text-muted-foreground">
              <CheckCircle className="h-12 w-12 mx-auto mb-3 text-green-500" />
              <p>No hay solicitudes ARCO pendientes</p>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
