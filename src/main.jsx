import React, { useEffect, useMemo, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  BarChart3, Boxes, ChevronRight, CircleDollarSign, ClipboardList,
  Clock3, LayoutDashboard, PackageCheck, RefreshCw, Search,
  ShoppingBag, Sparkles, Truck, X
} from "lucide-react";
import {
  ResponsiveContainer, LineChart, Line, XAxis, YAxis, CartesianGrid,
  Tooltip, BarChart, Bar, PieChart, Pie, Cell, Legend
} from "recharts";
import "./styles.css";

const API = import.meta.env.VITE_API_URL || "http://localhost:8000";

const fallback = {
  currency: "INR",
  totalOrders: 5,
  totalRevenue: 260891.65,
  delayedOrders: 2,
  revenueTrend: [{ month: "2026-08", revenue: 260891.65, orders: 5 }],
  categoryRevenue: [
    { category: "Electronics", revenue: 214980.40 },
    { category: "Accessories", revenue: 17170.20 },
    { category: "Clothing", revenue: 16693.25 }
  ],
  deliveryPerformance: [
    { status: "Delivered", orders: 3 },
    { status: "Delayed", orders: 2 }
  ]
};

const navItems = [
  { id: "dashboard", label: "Dashboard", icon: LayoutDashboard },
  { id: "orders", label: "Orders", icon: ClipboardList },
  { id: "products", label: "Products", icon: ShoppingBag },
  { id: "shipments", label: "Shipments", icon: Truck }
];

function money(n) {
  return new Intl.NumberFormat("en-IN", {
    style: "currency", currency: "INR", maximumFractionDigits: 0
  }).format(Number(n || 0));
}

function normalizeSummary(data) {
  return {
    ...fallback,
    ...data,
    revenueTrend: Array.isArray(data?.revenueTrend) ? data.revenueTrend : fallback.revenueTrend,
    categoryRevenue: Array.isArray(data?.categoryRevenue) ? data.categoryRevenue : fallback.categoryRevenue,
    deliveryPerformance: Array.isArray(data?.deliveryPerformance) ? data.deliveryPerformance : fallback.deliveryPerformance
  };
}

function App() {
  const [page, setPage] = useState("dashboard");
  const [summary, setSummary] = useState(fallback);
  const [loading, setLoading] = useState(true);
  const [connected, setConnected] = useState(false);
  const [query, setQuery] = useState("");
  const [dark, setDark] = useState(false);

  const loadSummary = async () => {
    setLoading(true);
    try {
      const res = await fetch(`${API}/analytics/summary`);
      if (!res.ok) throw new Error("API error");
      const json = await res.json();
      setSummary(normalizeSummary(json));
      setConnected(true);
    } catch {
      setSummary(fallback);
      setConnected(false);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { loadSummary(); }, []);

  const filteredCategories = useMemo(() =>
    summary.categoryRevenue.filter(x =>
      String(x.category).toLowerCase().includes(query.toLowerCase())
    ), [summary.categoryRevenue, query]);

  return (
    <div className={dark ? "app dark" : "app"}>
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon"><Sparkles size={22}/></div>
          <div>
            <div className="brand-name">OrderIQ</div>
            <div className="brand-sub">Smart Analytics</div>
          </div>
        </div>

        <div className="profile-card">
          <div className="avatar">A</div>
          <div>
            <b>Analytics</b>
            <span>Company Exercise</span>
          </div>
        </div>

        <nav>
          {navItems.map(({id, label, icon: Icon}) => (
            <button key={id} className={page === id ? "nav active" : "nav"} onClick={() => setPage(id)}>
              <Icon size={19}/><span>{label}</span><ChevronRight size={15} className="nav-arrow"/>
            </button>
          ))}
        </nav>

        <div className="side-bottom">
          <div className="mini-tip">
            <Sparkles size={17}/>
            <div><b>Fresh look</b><span>Colorful edition</span></div>
          </div>
          <button className="theme-btn" onClick={() => setDark(v => !v)}>
            {dark ? "☀ Light mode" : "◐ Dark mode"}
          </button>
        </div>
      </aside>

      <main className="content">
        <header className="topbar">
          <div>
            <div className="eyebrow">DATA ANALYTICS • COMPANY EXERCISE</div>
            <h1>{page === "dashboard" ? "Order Dashboard" : page[0].toUpperCase()+page.slice(1)}</h1>
            <p>{page === "dashboard" ? "A bright, modern view of revenue, orders and delivery performance." : `Explore your ${page} data in one place.`}</p>
          </div>
          <div className="top-actions">
            <div className="connection"><span className={connected ? "dot online" : "dot"}></span>{connected ? "API connected" : "Demo data"}</div>
            <button className="refresh" onClick={loadSummary}><RefreshCw size={17}/>{loading ? "Loading" : "Refresh"}</button>
          </div>
        </header>

        {page === "dashboard" ? (
          <>
            <section className="filters">
              <label>From<input type="date"/></label>
              <label>To<input type="date"/></label>
              <label>Category<select><option>All categories</option><option>Electronics</option><option>Accessories</option><option>Clothing</option></select></label>
              <label>Status<select><option>All statuses</option><option>Delivered</option><option>Delayed</option></select></label>
            </section>

            <section className="kpis">
              <Kpi title="Total Orders" value={summary.totalOrders} icon={ClipboardList} tone="purple" note="Orders in selected range"/>
              <Kpi title="Total Revenue" value={money(summary.totalRevenue)} icon={CircleDollarSign} tone="pink" note="Converted to INR"/>
              <Kpi title="Delayed Orders" value={summary.delayedOrders} icon={Clock3} tone="orange" note="Orders delivered late"/>
              <Kpi title="On-time Rate" value={`${Math.round(((summary.totalOrders-summary.delayedOrders)/Math.max(summary.totalOrders,1))*100)}%`} icon={PackageCheck} tone="green" note="Delivery health"/>
            </section>

            <section className="grid-two">
              <Card title="Revenue Trend" subtitle="Monthly performance" icon={BarChart3} className="chart-card">
                <div className="toggle"><span className="selected">Revenue</span><span>Orders</span></div>
                <ResponsiveContainer width="100%" height={270}>
                  <LineChart data={summary.revenueTrend}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false}/>
                    <XAxis dataKey="month"/><YAxis tickFormatter={v => `₹${Math.round(v/1000)}k`}/>
                    <Tooltip formatter={(v) => [money(v), "Revenue"]}/>
                    <Line type="monotone" dataKey="revenue" stroke="#7c3aed" strokeWidth={4} dot={{r:5}}/>
                  </LineChart>
                </ResponsiveContainer>
              </Card>

              <Card title="Delivery Performance" subtitle="On-time vs delayed" icon={Truck}>
                <ResponsiveContainer width="100%" height={270}>
                  <PieChart>
                    <Pie data={summary.deliveryPerformance} dataKey="orders" nameKey="status" cx="50%" cy="48%" outerRadius={90} innerRadius={48} paddingAngle={5}>
                      {summary.deliveryPerformance.map((_, i) => <Cell key={i} fill={i === 0 ? "#8b5cf6" : "#fb7185"}/>)}
                    </Pie>
                    <Tooltip/>
                    <Legend/>
                  </PieChart>
                </ResponsiveContainer>
              </Card>
            </section>

            <section className="card category-card">
              <div className="card-head">
                <div><h2>Category-wise Revenue</h2><p>Revenue grouped by product category</p></div>
                <div className="search"><Search size={16}/><input placeholder="Search category..." value={query} onChange={e=>setQuery(e.target.value)}/></div>
              </div>
              <ResponsiveContainer width="100%" height={280}>
                <BarChart data={filteredCategories} margin={{top:10,right:20,left:0,bottom:10}}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false}/>
                  <XAxis dataKey="category"/><YAxis tickFormatter={v => `₹${Math.round(v/1000)}k`}/>
                  <Tooltip formatter={(v) => [money(v), "Revenue"]}/>
                  <Bar dataKey="revenue" radius={[10,10,0,0]} fill="#ec4899"/>
                </BarChart>
              </ResponsiveContainer>
            </section>
          </>
        ) : (
          <section className="placeholder-grid">
            <div className="big-message">
              <div className="big-icon">{page === "orders" ? <ClipboardList/> : page === "products" ? <ShoppingBag/> : <Truck/>}</div>
              <h2>{page[0].toUpperCase()+page.slice(1)} workspace</h2>
              <p>This colorful navigation view is ready for the corresponding API table. Your existing dashboard API remains connected.</p>
              <button className="primary" onClick={() => setPage("dashboard")}>Back to dashboard</button>
            </div>
            <div className="stat-stack">
              <div className="small-stat"><span>Records</span><b>{summary.totalOrders}</b></div>
              <div className="small-stat"><span>Revenue</span><b>{money(summary.totalRevenue)}</b></div>
              <div className="small-stat"><span>Delayed</span><b>{summary.delayedOrders}</b></div>
            </div>
          </section>
        )}

        <footer>OrderIQ • Colorful Analytics Edition • React + Python</footer>
      </main>
    </div>
  );
}

function Kpi({title,value,icon:Icon,tone,note}) {
  return <div className={`kpi ${tone}`}>
    <div className="kpi-top"><span>{title}</span><div className="kpi-icon"><Icon size={20}/></div></div>
    <strong>{value}</strong><small>{note}</small>
  </div>
}

function Card({title,subtitle,icon:Icon,children,className=""}) {
  return <div className={`card ${className}`}>
    <div className="card-head"><div><h2>{title}</h2><p>{subtitle}</p></div><div className="card-icon"><Icon size={19}/></div></div>
    {children}
  </div>
}

createRoot(document.getElementById("root")).render(<App />);