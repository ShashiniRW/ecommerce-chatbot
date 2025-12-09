// components/Sidebar.tsx
"use client";

import {
  Home,
  ShoppingBag,
  Package,
  BarChart3,
  Settings,
  Heart,
  Shield,
} from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";

export default function Sidebar() {
  const pathname = usePathname();

  const menuItems = [
    { icon: Home, label: "Dashboard", href: "/", active: pathname === "/" },
    { icon: ShoppingBag, label: "Products", href: "#", active: false },
    { icon: Package, label: "Orders", href: "#", active: false },
    { icon: Heart, label: "Wishlist", href: "#", active: false },
    { icon: BarChart3, label: "Analytics", href: "#", active: false },
    { icon: Settings, label: "Settings", href: "#", active: false },
  ];

  return (
    <aside className="w-64 bg-white border-r border-gray-200 min-h-screen">
      <div className="p-6 space-y-2">
        {menuItems.map((item, index) =>
          item.href === "#" ? (
            <button
              key={index}
              className={`w-full flex items-center space-x-3 px-4 py-3 rounded-lg transition ${
                item.active
                  ? "bg-gradient-to-r from-blue-600 to-purple-600 text-white shadow-lg"
                  : "text-gray-600 hover:bg-gray-100"
              }`}
            >
              <item.icon className="w-5 h-5" />
              <span className="font-medium">{item.label}</span>
            </button>
          ) : (
            <Link key={index} href={item.href}>
              <button
                className={`w-full flex items-center space-x-3 px-4 py-3 rounded-lg transition ${
                  item.active
                    ? "bg-gradient-to-r from-blue-600 to-purple-600 text-white shadow-lg"
                    : "text-gray-600 hover:bg-gray-100"
                }`}
              >
                <item.icon className="w-5 h-5" />
                <span className="font-medium">{item.label}</span>
              </button>
            </Link>
          )
        )}

        {/* Admin Section */}
        <div className="pt-6 mt-6 border-t border-gray-200">
          <p className="text-xs font-semibold text-gray-400 uppercase mb-2 px-4">
            Admin
          </p>
          <Link href="/admin">
            <button
              className={`w-full flex items-center space-x-3 px-4 py-3 rounded-lg transition ${
                pathname === "/admin"
                  ? "bg-gradient-to-r from-emerald-600 to-teal-600 text-white shadow-lg"
                  : "text-gray-600 hover:bg-gray-100"
              }`}
            >
              <Shield className="w-5 h-5" />
              <span className="font-medium">Admin Panel</span>
            </button>
          </Link>
        </div>
      </div>
    </aside>
  );
}
