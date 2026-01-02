import Link from 'next/link'
import { Shield, CheckCircle, FileText, Bell, TrendingUp, Lock } from 'lucide-react'
import { Button } from '@/components/ui/Button'

export default function HomePage() {
  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-900 to-slate-800">
      {/* Header */}
      <header className="container mx-auto px-6 py-4 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Shield className="h-8 w-8 text-emerald-400" />
          <span className="text-xl font-bold text-white">Ecuador Data Guard</span>
        </div>
        <div className="flex items-center gap-4">
          <Link href="/login">
            <Button variant="ghost" className="text-white hover:bg-white/10">
              Iniciar Sesión
            </Button>
          </Link>
          <Link href="/register">
            <Button className="bg-emerald-500 hover:bg-emerald-600 text-white">
              Regístrate Gratis
            </Button>
          </Link>
        </div>
      </header>

      {/* Hero */}
      <section className="container mx-auto px-6 py-20 text-center">
        <h1 className="text-5xl font-bold text-white mb-6">
          Cumplimiento LOPDP con Inteligencia Artificial
        </h1>
        <p className="text-xl text-slate-300 mb-10 max-w-2xl mx-auto">
          Sistema de IA local (On-Premise) para ayudar a tu empresa a cumplir con la 
          Ley Orgánica de Protección de Datos Personales de Ecuador.
        </p>
        <div className="flex items-center justify-center gap-4">
          <Link href="/register">
            <Button size="lg" className="bg-emerald-500 hover:bg-emerald-600 text-white">
              Comenzar Gratuitamente
            </Button>
          </Link>
          <Link href="/dashboard/gap-analysis">
            <Button size="lg" variant="outline" className="text-white border-white hover:bg-white/10">
              Realizar Diagnóstico
            </Button>
          </Link>
        </div>
      </section>

      {/* Features */}
      <section className="container mx-auto px-6 py-20">
        <h2 className="text-3xl font-bold text-white text-center mb-12">
          Todo lo que necesitas para cumplir la LOPDP
        </h2>
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
          <FeatureCard
            icon={FileText}
            title="Diagnóstico de Brechas"
            description="Análisis automatizado de cumplimiento LOPDP con recomendaciones IA"
          />
          <FeatureCard
            icon={Shield}
            title="Gestión ARCO-PAL"
            description="Administra solicitudes de Acceso, Rectificación, Cancelación y Oposición"
          />
          <FeatureCard
            icon={Bell}
            title="Alertas de Plazos"
            description="Recordatorios automáticos para registro DPD (31/12/2025) y más"
          />
          <FeatureCard
            icon={TrendingUp}
            title="Cálculo de Multas"
            description="Estima sanciones potenciales (hasta 1% del volumen de negocio)"
          />
          <FeatureCard
            icon={CheckCircle}
            title="Registros RAT"
            description="Genera y gestiona el Registro de Actividades de Tratamiento"
          />
          <FeatureCard
            icon={Lock}
            title="Privacidad desde el Diseño"
            description="Protección de PII integrada en todos los procesos"
          />
        </div>
      </section>

      {/* CTA */}
      <section className="container mx-auto px-6 py-20 text-center">
        <div className="bg-emerald-600 rounded-2xl p-12 text-white">
          <h2 className="text-3xl font-bold mb-4">
            ¿Tu empresa está lista para la LOPDP?
          </h2>
          <p className="text-emerald-100 mb-8 max-w-xl mx-auto">
            Realiza un diagnóstico gratuito y descubre qué tan compliant está tu empresa 
            con la normativa de protección de datos personales.
          </p>
          <Link href="/dashboard/gap-analysis">
            <Button size="lg" className="bg-white text-emerald-600 hover:bg-emerald-50">
              Hacer Diagnóstico Gratis
            </Button>
          </Link>
        </div>
      </section>

      {/* Footer */}
      <footer className="container mx-auto px-6 py-8 border-t border-slate-700 text-center text-slate-400">
        <p>© 2025 Ecuador Data Guard. Todos los derechos reservados.</p>
        <p className="text-sm mt-2">
          Sistema de IA local. Tus datos nunca abandonan tu infraestructura.
        </p>
      </footer>
    </div>
  )
}

function FeatureCard({ icon: Icon, title, description }: {
  icon: React.ElementType
  title: string
  description: string
}) {
  return (
    <div className="bg-slate-800 rounded-xl p-6 hover:bg-slate-700 transition-colors">
      <div className="h-12 w-12 bg-emerald-500/20 rounded-lg flex items-center justify-center mb-4">
        <Icon className="h-6 w-6 text-emerald-400" />
      </div>
      <h3 className="text-xl font-semibold text-white mb-2">{title}</h3>
      <p className="text-slate-400">{description}</p>
    </div>
  )
}
