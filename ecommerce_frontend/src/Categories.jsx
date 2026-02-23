import { useEffect, useState } from "react";
import axios from "axios";
import { useNavigate } from "react-router-dom";
import Navbar from "./Navbar";

// Simple emoji icons per category name pattern
const getCatIcon = (name = "") => {
  const n = name.toLowerCase();
  if (n.includes("phone") || n.includes("mobile")) return "📱";
  if (n.includes("laptop") || n.includes("computer")) return "💻";
  if (n.includes("cloth") || n.includes("fashion") || n.includes("wear")) return "👗";
  if (n.includes("shoe") || n.includes("footwear")) return "👟";
  if (n.includes("book")) return "📚";
  if (n.includes("toy") || n.includes("game")) return "🎮";
  if (n.includes("kitchen") || n.includes("home")) return "🏠";
  if (n.includes("sport") || n.includes("fitness")) return "⚽";
  if (n.includes("beauty") || n.includes("health")) return "✨";
  if (n.includes("food") || n.includes("grocery")) return "🛒";
  if (n.includes("watch") || n.includes("jewel")) return "⌚";
  if (n.includes("camera") || n.includes("photo")) return "📷";
  return "🏷️";
};

export default function Categories() {
  const navigate = useNavigate();
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const token = localStorage.getItem("access_token");

  useEffect(() => {
    if (!token) { navigate("/login"); return; }

    axios
      .get("http://127.0.0.1:8000/api/categories/", {
        headers: { Authorization: `Bearer ${token}` },
      })
      .then((res) => { setCategories(res.data); setLoading(false); })
      .catch(() => setLoading(false));
  }, [navigate]);

  return (
    <div className="min-h-screen">
      <Navbar />
      <div className="container">
        <div className="page-header">
          <h2 className="page-title">Browse Categories</h2>
          <p className="page-subtitle">
            {loading ? "Loading..." : `${categories.length} categories available`}
          </p>
        </div>

        {loading && (
          <div className="state-center loading">
            <span className="state-icon">⏳</span>
            Loading categories...
          </div>
        )}

        {!loading && categories.length === 0 && (
          <div className="state-center">
            <span className="state-icon">📭</span>
            No categories found
          </div>
        )}

        {!loading && categories.length > 0 && (
          <div className="grid grid-3">
            {categories.map((category) => (
              <div
                key={category.id}
                className="category-card"
                onClick={() => navigate(`/products/${category.id}`)}
              >
                <span className="cat-icon">{getCatIcon(category.name)}</span>
                <h3>{category.name}</h3>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}