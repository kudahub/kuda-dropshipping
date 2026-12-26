import React, { useEffect, useState } from "react";
import ReactDOM from "react-dom/client";
import "./styles.css";

const categories = [
  "Living Room",
  "Bedroom",
  "Home Appliances",
  "Technology",
  "Home & Office",
];

function App() {
  const [analytics, setAnalytics] = useState(null);

  useEffect(() => {
    fetch("http://127.0.0.1:8000/analytics/summary")
      .then((response) => response.ok ? response.json() : null)
      .then(setAnalytics)
      .catch(() => setAnalytics(null));
  }, []);

  return (
    <main>
      <header className="topbar">
        <a className="brand" href="/" aria-label="Kuda home">KUDA</a>
        <nav aria-label="Main navigation">
          {categories.map((category) => (
            <a href={`#${category.toLowerCase().replaceAll(" ", "-")}`} key={category}>
              {category}
            </a>
          ))}
        </nav>
      </header>

      <section className="hero">
        <div>
          <p className="eyebrow">South African living, thoughtfully supplied</p>
          <h1>Comfort for every room.</h1>
          <p>
            A connected home collection spanning furniture, appliances and technology.
          </p>
          <a className="primary" href="#catalogue">Explore the catalogue</a>
        </div>
      </section>

      <section id="catalogue" className="categories">
        {categories.map((category) => (
          <article key={category}>
            <h2>{category}</h2>
            <p>Browse verified, supplier-confirmed options.</p>
          </article>
        ))}
      </section>

      <section className="dashboard" aria-labelledby="dashboard-title">
        <div>
          <p className="eyebrow">Internal dashboard</p>
          <h2 id="dashboard-title">Launch snapshot</h2>
        </div>
        {analytics ? (
          <div className="metric-grid">
            <article><strong>{analytics.published_products}</strong><span>Published products</span></article>
            <article><strong>{analytics.confirmed_suppliers}</strong><span>Confirmed suppliers</span></article>
            <article><strong>{analytics.order_count}</strong><span>Orders</span></article>
            <article><strong>R{analytics.paid_revenue}</strong><span>Paid revenue</span></article>
          </div>
        ) : (
          <p>Start the local API at port 8000 to load analytics.</p>
        )}
      </section>

      <section className="checkout-preview" aria-labelledby="checkout-title">
        <div>
          <p className="eyebrow">Prototype checkout</p>
          <h2 id="checkout-title">Order details</h2>
          <p>Customer and fulfilment details are collected securely in production.</p>
        </div>
        <form onSubmit={(event) => event.preventDefault()}>
          <label>
            Full name
            <input name="fullName" autoComplete="name" required />
          </label>
          <label>
            Email
            <input name="email" type="email" autoComplete="email" required />
          </label>
          <label>
            Province
            <select name="province" required defaultValue="">
              <option value="" disabled>Select province</option>
              <option>Gauteng</option>
              <option>Western Cape</option>
              <option>KwaZulu-Natal</option>
              <option>Eastern Cape</option>
              <option>Free State</option>
              <option>Limpopo</option>
              <option>Mpumalanga</option>
              <option>North West</option>
              <option>Northern Cape</option>
            </select>
          </label>
          <button className="primary" type="submit" disabled>
            Payment unavailable until launch verification
          </button>
        </form>
      </section>
    </main>
  );
}

ReactDOM.createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
);
