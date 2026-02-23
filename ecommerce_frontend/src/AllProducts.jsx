import { useEffect, useState, useMemo } from "react";
import axios from "axios";
import { useNavigate } from "react-router-dom";
import Navbar from "./Navbar";

const PAGE_SIZE = 12;

export default function AllProducts() {
  const navigate = useNavigate();
  const [categories, setCategories] = useState([]);
  const [allProducts, setAllProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [currentPage, setCurrentPage] = useState(1);
  const [selectedCategory, setSelectedCategory] = useState("all");
  const token = localStorage.getItem("access_token");

  useEffect(() => {
    if (!token) { navigate("/login"); return; }

    axios
      .get("http://127.0.0.1:8000/api/categories/", {
        headers: { Authorization: `Bearer ${token}` },
      })
      .then((res) => {
        const cats = res.data;
        setCategories(cats);
        return Promise.all(
          cats.map((cat) =>
            axios
              .get(`http://127.0.0.1:8000/api/products/${cat.id}/`, {
                headers: { Authorization: `Bearer ${token}` },
              })
              .then((r) =>
                (r.data.results || []).map((p) => ({
                  ...p,
                  category_name: cat.name,
                  category_id: cat.id,
                }))
              )
              .catch(() => [])
          )
        );
      })
      .then((results) => {
        setAllProducts(results.flat());
        setLoading(false);
      })
      .catch(() => setLoading(false));
  }, [navigate]);

  // Filter by selected category
  const filtered = useMemo(() => {
    if (selectedCategory === "all") return allProducts;
    return allProducts.filter((p) => String(p.category_id) === selectedCategory);
  }, [allProducts, selectedCategory]);

  const totalPages = Math.ceil(filtered.length / PAGE_SIZE);
  const paginated = filtered.slice((currentPage - 1) * PAGE_SIZE, currentPage * PAGE_SIZE);

  const handleCategoryChange = (val) => {
    setSelectedCategory(val);
    setCurrentPage(1);
  };

  return (
    <div className="min-h-screen">
      <Navbar />
      <div className="container">
        <div className="page-header">
          <h2 className="page-title">All Products</h2>
          <p className="page-subtitle">
            {loading
              ? "Loading..."
              : `${filtered.length} products across ${categories.length} categories`}
          </p>
        </div>

        {/* Category Filter */}
        {!loading && categories.length > 0 && (
          <div
            style={{
              display: "flex",
              gap: "8px",
              flexWrap: "wrap",
              marginBottom: "1.8rem",
            }}
          >
            <button
              className={`btn ${selectedCategory === "all" ? "btn-primary" : "btn-ghost"}`}
              style={{ fontSize: "0.8rem", padding: "7px 16px" }}
              onClick={() => handleCategoryChange("all")}
            >
              All
            </button>
            {categories.map((cat) => (
              <button
                key={cat.id}
                className={`btn ${String(selectedCategory) === String(cat.id) ? "btn-primary" : "btn-ghost"}`}
                style={{ fontSize: "0.8rem", padding: "7px 16px" }}
                onClick={() => handleCategoryChange(String(cat.id))}
              >
                {cat.name}
              </button>
            ))}
          </div>
        )}

        {loading && (
          <div className="state-center loading">
            <span className="state-icon">⏳</span>
            Loading all products...
          </div>
        )}

        {!loading && filtered.length === 0 && (
          <div className="state-center">
            <span className="state-icon">📭</span>
            No products found
          </div>
        )}

        {!loading && paginated.length > 0 && (
          <>
            <div className="grid grid-4">
              {paginated.map((product) => (
                <div
                  key={`${product.category_id}-${product.id}`}
                  className="product-card"
                  onClick={() => navigate(`/products/${product.category_id}`)}
                >
                  <span className="product-badge">{product.category_name}</span>
                  <div className="product-name">{product.p_name}</div>
                  <p className="product-desc">{product.desc}</p>
                  <div className="product-price">
                    ₹{Number(product.price).toLocaleString()}
                  </div>
                </div>
              ))}
            </div>

            {totalPages > 1 && (
              <div className="pagination">
                <button
                  className="page-btn"
                  onClick={() => { setCurrentPage((p) => p - 1); window.scrollTo(0, 0); }}
                  disabled={currentPage === 1}
                >
                  ← Previous
                </button>

                <span className="pagination-info">
                  Page {currentPage} of {totalPages}
                </span>

                <button
                  className="page-btn"
                  onClick={() => { setCurrentPage((p) => p + 1); window.scrollTo(0, 0); }}
                  disabled={currentPage === totalPages}
                >
                  Next →
                </button>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
}