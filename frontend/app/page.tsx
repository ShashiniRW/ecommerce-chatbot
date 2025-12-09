// app/page.tsx
"use client";

import { useState, useEffect } from "react";
import Navbar from "@/components/navbar";
import Sidebar from "@/components/sidebar";
import ChatBot from "@/components/chatbot";
import FloatingChatButton from "@/components/floatingchatbutton";
import {
  Package,
  ShoppingBag,
  TrendingUp,
  Users,
  Star,
  ShoppingCart,
} from "lucide-react";
import { useCart } from "@/contexts/cartcontext";
import { useAuth } from "@/contexts/authcontext";

export default function Dashboard() {
  const [chatOpen, setChatOpen] = useState(false);
  const [products, setProducts] = useState([]);
  const { addToCart } = useCart();
  const { isAuthenticated } = useAuth();

  const stats = [
    {
      icon: Package,
      label: "Total Orders",
      value: "1,234",
      change: "+12%",
      color: "from-blue-500 to-blue-600",
    },
    {
      icon: ShoppingBag,
      label: "Products",
      value: "567",
      change: "+8%",
      color: "from-purple-500 to-purple-600",
    },
    {
      icon: TrendingUp,
      label: "Revenue",
      value: "$45.2K",
      change: "+23%",
      color: "from-emerald-500 to-emerald-600",
    },
    {
      icon: Users,
      label: "Customers",
      value: "8,234",
      change: "+15%",
      color: "from-orange-500 to-orange-600",
    },
  ];

  useEffect(() => {
    loadProducts();
  }, []);

  const loadProducts = async () => {
    try {
      const response = await fetch("http://localhost:8080/api/products");
      const data = await response.json();
      setProducts(data.slice(0, 6)); // Show first 6 products
    } catch (error) {
      console.error("Error loading products:", error);
    }
  };

  const handleAddToCart = (product: any) => {
    if (!isAuthenticated) {
      alert("Please login to add items to cart");
      return;
    }
    addToCart(product);
    alert(`${product.name} added to cart!`);
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />

      <div className="flex">
        <Sidebar />

        <main className="flex-1 p-8">
          {/* Hero Section */}
          <div className="bg-gradient-to-r from-blue-600 via-purple-600 to-pink-600 rounded-3xl p-8 mb-8 text-white">
            <h1 className="text-4xl font-bold mb-2">Welcome back! 👋</h1>
            <p className="text-blue-100">
              Here's what's happening with your store today.
            </p>
          </div>

          {/* Stats Grid */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
            {stats.map((stat, index) => (
              <div
                key={index}
                className="bg-white rounded-2xl p-6 shadow-sm hover:shadow-lg transition"
              >
                <div className="flex items-center justify-between mb-4">
                  <div
                    className={`w-12 h-12 bg-gradient-to-br ${stat.color} rounded-xl flex items-center justify-center`}
                  >
                    <stat.icon className="w-6 h-6 text-white" />
                  </div>
                  <span className="text-sm font-semibold text-emerald-600">
                    {stat.change}
                  </span>
                </div>
                <p className="text-gray-600 text-sm mb-1">{stat.label}</p>
                <p className="text-3xl font-bold text-gray-800">{stat.value}</p>
              </div>
            ))}
          </div>

          {/* Featured Products */}
          <div className="mb-8">
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-2xl font-bold text-gray-800">
                Featured Products
              </h2>
              <button className="text-blue-600 hover:text-blue-700 font-semibold">
                View All →
              </button>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {products.map((product: any) => (
                <div
                  key={product.product_id}
                  className="bg-white rounded-2xl shadow-sm hover:shadow-xl transition overflow-hidden group"
                >
                  <div className="relative h-48 bg-gradient-to-br from-blue-50 to-purple-50 flex items-center justify-center">
                    <ShoppingBag className="w-20 h-20 text-blue-600 opacity-20 group-hover:scale-110 transition-transform" />
                    <div className="absolute top-3 right-3 bg-gradient-to-r from-blue-600 to-purple-600 text-white px-3 py-1 rounded-full text-sm font-bold">
                      ${product.price.toFixed(2)}
                    </div>
                    {product.stock < 10 && (
                      <div className="absolute top-3 left-3 bg-red-500 text-white px-3 py-1 rounded-full text-xs font-bold">
                        Low Stock
                      </div>
                    )}
                  </div>
                  <div className="p-5">
                    <h3 className="font-bold text-gray-800 mb-2">
                      {product.name}
                    </h3>
                    <p className="text-sm text-gray-600 mb-3 line-clamp-2">
                      {product.description}
                    </p>
                    <div className="flex items-center justify-between mb-3">
                      <span className="text-xs bg-purple-100 text-purple-700 px-3 py-1 rounded-full font-medium">
                        {product.category}
                      </span>
                      <div className="flex items-center space-x-1">
                        <Star className="w-4 h-4 fill-yellow-400 text-yellow-400" />
                        <span className="text-sm font-semibold text-gray-700">
                          {product.rating || 4.5}
                        </span>
                      </div>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-xs text-gray-500">
                        Stock: {product.stock}
                      </span>
                      <button
                        onClick={() => handleAddToCart(product)}
                        disabled={product.stock === 0}
                        className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-semibold transition ${
                          product.stock === 0
                            ? "bg-gray-300 text-gray-500 cursor-not-allowed"
                            : "bg-gradient-to-r from-blue-600 to-purple-600 text-white hover:opacity-90"
                        }`}
                      >
                        <ShoppingCart className="w-4 h-4" />
                        {product.stock === 0 ? "Out of Stock" : "Add to Cart"}
                      </button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </main>
      </div>

      {/* Floating Chat */}
      <FloatingChatButton
        isOpen={chatOpen}
        onClick={() => setChatOpen(!chatOpen)}
      />
      <ChatBot isOpen={chatOpen} onClose={() => setChatOpen(false)} />
    </div>
  );
}
