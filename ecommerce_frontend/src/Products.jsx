import { useEffect, useState } from "react";
import axios from "axios";
import { useParams, useNavigate } from "react-router-dom";
import Navbar from "./Navbar";

const PAGE_SIZE = 10;

function Products() {
  const { categoryId } = useParams();
  const navigate = useNavigate();
  const [products, setProducts] = useState([]);
  const [nextPage, setNextPage] = useState(null);
  const [prevPage, setPrevPage] = useState(null);
  const [count, setCount] = useState(0);
  const [currentPage, setCurrentPage] = useState(1);
  const [loading, setLoading] = useState(false);
  const [categoryName, setCategoryName] = useState("");
  const token = localStorage.getItem("access_token");

  const fetchProducts = (url) => {
    setLoading(true);
    axios
      .get(url, { headers: { Authorization: `Bearer ${token}` } })
      .then((res) => {
        setProducts(res.data.results || []);
        setNextPage(res.data.next);
        setPrevPage(res.data.previous);
        setCount(res.data.count || 0);
        setLoading(false);
        // Grab category name from first product if available
        if (res.data.results?.[0]?.category_name) {
          setCategoryName(res.data.results[0].category_name);
        }
      })
      .catch(() => setLoading(false));
  };

  useEffect(() => {
    if (!token) { navigate("/login"); return; }
    fetchProducts(`http://127.0.0.1:8000/api/products/${categoryId}/`);
    setCurrentPage(1);
  }, [categoryId]);

  const goToNextPage = () => {
    if (nextPage) { fetchProducts(nextPage); setCurrentPage((p) => p + 1); window.scrollTo(0,0); }
  };
  const goToPrevPage = () => {
    if (prevPage) { fetchProducts(prevPage); setCurrentPage((p) => p - 1); window.scrollTo(0,0); }
  };

  const totalPages = Math.ceil(count / PAGE_SIZE);

  return (
    <div className="min-h-screen">
      <Navbar />
      <div className="container">
        <div className="page-header flex justify-between items-center" style={{ flexWrap: "wrap", gap: "1rem" }}>
          <div>
            <h2 className="page-title">
              {categoryName || "Products"}
            </h2>
            <p className="page-subtitle">
              {loading
                ? "Loading..."
                : `${count} product${count !== 1 ? "s" : ""} found`}
            </p>
          </div>
          <button
            onClick={() => navigate("/categories")}
            className="btn btn-ghost"
          >
            ← Back to Categories
          </button>
        </div>

        {loading && (
          <div className="state-center loading">
            <span className="state-icon">⏳</span>
            Loading products...
          </div>
        )}

        {!loading && products.length === 0 && (
          <div className="state-center">
            <span className="state-icon">📦</span>
            No products found in this category
          </div>
        )}

        {!loading && products.length > 0 && (
          <>
            <div className="grid grid-3">
              {products.map((p) => (
                <div key={p.id} className="product-card">
                  <div className="product-name">{p.p_name}</div>
                  <p className="product-desc">{p.desc}</p>
                  <div className="product-price">₹{Number(p.price).toLocaleString()}</div>
                </div>
              ))}
            </div>

            {totalPages > 1 && (
              <div className="pagination">
                <button
                  className="page-btn"
                  onClick={goToPrevPage}
                  disabled={!prevPage}
                >
                  ← Previous
                </button>

                <span className="pagination-info">
                  Page {currentPage} of {totalPages}
                </span>

                <button
                  className="page-btn"
                  onClick={goToNextPage}
                  disabled={!nextPage}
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

export default Products;