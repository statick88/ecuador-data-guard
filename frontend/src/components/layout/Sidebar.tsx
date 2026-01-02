'use client'

import Link from 'next/link'
import { usePathname } from 'next/navigation'
import { cn } from '@/lib/utils'
import { useAuthStore } from '@/store/authStore'
import {
  LayoutDashboard,
  FileSearch,
  Shield,
  FileText,
  Bell,
  Settings,
  Users,
  Building2,
  LogOut,
  Menu,
  ChevronLeft,
} from 'lucide-react'
import { Button } from '@/components/ui/Button'
import { useSidebar } from '@/store/uiStore'

const navigation = [
  { name: 'Dashboard', href: '/dashboard', icon: LayoutDashboard },
  { name: 'Diagnóstico', href: '/dashboard/gap-analysis', icon: FileSearch },
  { name: 'ARCO-PAL', href: '/dashboard/arco', icon: Shield },
  { name: 'Registros RAT', href: '/dashboard/rat', icon: FileText },
  { name: 'Notificaciones', href: '/dashboard/notifications', icon: Bell, badge: 3 },
]

const adminNavigation = [
  { name: 'Empresas', href: '/dashboard/admin/companies', icon: Building2 },
  { name: 'Usuarios', href: '/dashboard/admin/users', icon: Users },
]

export function Sidebar() {
  const pathname = usePathname()
  const { user } = useAuthStore()
  const { open, toggle } = useSidebar()

  const isActive = (href: string) => pathname === href || pathname.startsWith(href + '/')

  const role = user?.role

  return (
    <aside
      className={cn(
        'fixed inset-y-0 left-0 z-50 flex flex-col bg-slate-900 text-white transition-all duration-300',
        open ? 'w-64' : 'w-20'
      )}
    >
      {/* Logo */}
      <div className="flex h-16 items-center justify-between px-4 border-b border-slate-800">
        {open && (
          <Link href="/dashboard" className="flex items-center gap-2">
            <Shield className="h-8 w-8 text-emerald-400" />
            <span className="font-bold text-lg">Ecuador Data Guard</span>
          </Link>
        )}
        <Button
          variant="ghost"
          size="icon"
          onClick={toggle}
          className="text-slate-400 hover:text-white"
        >
          {open ? <ChevronLeft className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
        </Button>
      </div>

      {/* Navigation */}
      <nav className="flex-1 space-y-1 px-3 py-4 overflow-y-auto">
        {navigation.map((item) => {
          const Icon = item.icon
          const active = isActive(item.href)
          return (
            <Link
              key={item.name}
              href={item.href}
              className={cn(
                'flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors',
                active
                  ? 'bg-emerald-600 text-white'
                  : 'text-slate-400 hover:bg-slate-800 hover:text-white'
              )}
            >
              <Icon className="h-5 w-5 flex-shrink-0" />
              {open && (
                <>
                  <span>{item.name}</span>
                  {item.badge && (
                    <span className="ml-auto bg-red-500 text-white text-xs px-2 py-0.5 rounded-full">
                      {item.badge}
                    </span>
                  )}
                </>
              )}
            </Link>
          )
        })}

        {/* Admin section */}
        {(role === 'ADMIN' || role === 'DPD') && (
          <>
            <div className="pt-4 pb-2">
              {open && (
                <p className="px-3 text-xs font-semibold text-slate-500 uppercase tracking-wider">
                  Administración
                </p>
              )}
            </div>
            {adminNavigation.map((item) => {
              const Icon = item.icon
              const active = isActive(item.href)
              return (
                <Link
                  key={item.name}
                  href={item.href}
                  className={cn(
                    'flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors',
                    active
                      ? 'bg-emerald-600 text-white'
                      : 'text-slate-400 hover:bg-slate-800 hover:text-white'
                  )}
                >
                  <Icon className="h-5 w-5 flex-shrink-0" />
                  {open && <span>{item.name}</span>}
                </Link>
              )
            })}
          </>
        )}
      </nav>

      {/* Settings & Logout */}
      <div className="border-t border-slate-800 p-3 space-y-1">
        <Link
          href="/dashboard/settings"
          className={cn(
            'flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors',
            isActive('/dashboard/settings')
              ? 'bg-emerald-600 text-white'
              : 'text-slate-400 hover:bg-slate-800 hover:text-white'
          )}
        >
          <Settings className="h-5 w-5 flex-shrink-0" />
          {open && <span>Configuración</span>}
        </Link>
        <button
          className={cn(
            'flex w-full items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors text-slate-400 hover:bg-slate-800 hover:text-white'
          )}
        >
          <LogOut className="h-5 w-5 flex-shrink-0" />
          {open && <span>Cerrar Sesión</span>}
        </button>
      </div>
    </aside>
  )
}
