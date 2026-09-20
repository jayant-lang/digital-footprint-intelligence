"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Shield, PlusCircle, LayoutDashboard, FileText, Settings } from "lucide-react";

export default function Navigation() {
  const pathname = usePathname();

  const navItems = [
    { name: "Dashboard", href: "/", icon: LayoutDashboard },
    { name: "New Investigation", href: "/runs/new", icon: PlusCircle },
    { name: "Compliance Audit", href: "/audit", icon: FileText },
    { name: "Data Retention", href: "/settings", icon: Settings },
  ];

  return (
    <aside className="w-64 flex-shrink-0 bg-surface border-r border-border min-h-screen flex flex-col justify-between p-4">
      <div>
        {/* App Title & Badge */}
        <div className="flex items-center space-x-3 px-2 py-4 mb-6 border-b border-border">
          <div className="p-2 bg-accent text-white rounded-md flex items-center justify-center">
            <Shield className="w-5 h-5" />
          </div>
          <div>
            <h1 className="text-sm font-semibold tracking-tight text-accent">FOOTPRINT INTEL</h1>
            <span className="text-xs text-secondary">Neurax 3.0 • Domain 3</span>
          </div>
        </div>

        {/* Primary Navigation Links */}
        <nav className="space-y-1">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = pathname === item.href || (item.href !== "/" && pathname.startsWith(item.href));
            return (
              <Link
                key={item.name}
                href={item.href}
                className={`flex items-center space-x-3 px-3 py-2.5 rounded-md text-sm font-medium transition-colors ${
                  isActive
                    ? "bg-accent text-white shadow-sm"
                    : "text-secondary hover:text-text hover:bg-base"
                }`}
              >
                <Icon className={`w-4 h-4 ${isActive ? "text-white" : "text-support"}`} />
                <span>{item.name}</span>
              </Link>
            );
          })}
        </nav>
      </div>

      {/* Security & Evaluation Status Footer */}
      <div className="p-3 bg-base rounded-md border border-border text-xs space-y-1.5">
        <div className="flex items-center justify-between text-secondary">
          <span>Evaluation Mode</span>
          <span className="inline-flex items-center px-1.5 py-0.5 rounded text-[10px] font-semibold bg-success/10 text-success">
            ACTIVE
          </span>
        </div>
        <div className="text-[11px] text-secondary">
          OWASP ASVS 5.0 Baseline
        </div>
      </div>
    </aside>
  );
}
