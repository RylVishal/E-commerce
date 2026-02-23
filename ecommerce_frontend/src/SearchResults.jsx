import { useEffect, useState } from "react";
import axios from "axios";
import { useNavigate, useSearchParams } from "react-router-dom";
import Navbar from "./Navbar";

const PAGE_SIZE = 12;

export default function SearchResults() {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const query = searchParams.get("q") || "";

  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [currentPage, setCurrentPage] = useState(1);
  const [searchMeta, setSearchMeta] = useState(null);

  useEffect(() => {
    if (!query) return;
    const token = localStorage.getItem("access_token");
    if (!token) {
      navigate("/login");
      return;
    }

    setLoading(true);
    setCurrentPage(1);

    // ✅ CHANGED: Using /search/elastic/ instead of /search/fulltext/
    axios
      .get(
        `http://127.0.0.1:8000/api/search/elastic/?q=${encodeURIComponent(query)}&limit=100`,
        { headers: { Authorization: `Bearer ${token}` } }
      )
      .then((res) => {
        setResults(res.data.results || []);
        setSearchMeta(res.data);
        setLoading(false);
      })
      .catch((err) => {
        console.error("Search error:", err);
        setLoading(false);
      });
  }, [query, navigate]);

  const totalPages = Math.ceil(results.length / PAGE_SIZE);
  const paginated = results.slice(
    (currentPage - 1) * PAGE_SIZE,
    currentPage * PAGE_SIZE
  );

  return (
    <div className="min-h-screen">
      <Navbar />
      <div className="container">
        <div className="page-header">
          <h2 className="page-title">
            {loading ? "🔍 Searching..." : `Results for "${query}"`}
          </h2>

          {/* Show parsed query and filters (if backend returns them) */}
          {!loading && searchMeta && (
            <div className="search-info">
              {searchMeta.parsed_query && searchMeta.parsed_query !== query && (
                <p className="parsed-query">
                  Searching for: <strong>{searchMeta.parsed_query}</strong>
                </p>
              )}

              {/* Show detected filters */}
              {(searchMeta.filters?.min_price || searchMeta.filters?.max_price) && (
                <div className="detected-filters">
                  {searchMeta.filters.min_price && (
                    <span className="filter-badge">
                      Min: ₹{searchMeta.filters.min_price.toLocaleString()}
                    </span>
                  )}
                  {searchMeta.filters.max_price && (
                    <span className="filter-badge">
                      Max: ₹{searchMeta.filters.max_price.toLocaleString()}
                    </span>
                  )}
                </div>
              )}
            </div>
          )}

          <p className="page-subtitle">
            {loading ? (
              <>
                <span className="search-badge">⚡ Elasticsearch</span>
                Searching across all products...
              </>
            ) : (
              <>
                <span className="search-badge">⚡ Elasticsearch</span>
                {results.length} product{results.length !== 1 ? "s" : ""} found
                {searchMeta?.total && searchMeta.total !== results.length && (
                  <span style={{ color: '#6b7280', marginLeft: '8px' }}>
                    (showing {results.length} of {searchMeta.total})
                  </span>
                )}
              </>
            )}
          </p>
        </div>

        {loading && (
          <div className="state-center loading">
            <span className="state-icon">⚡</span>
            <p>Searching with Elasticsearch...</p>
            <p style={{ fontSize: '14px', color: '#9ca3af', marginTop: '8px' }}>
              Typo-tolerant • Lightning fast • Smart filtering
            </p>
          </div>
        )}

        {!loading && results.length === 0 && (
          <div className="state-center">
            <span className="state-icon">🔍</span>
            <p>No results found for "{query}"</p>
            <p style={{ fontSize: '14px', color: '#9ca3af', marginTop: '8px' }}>
              Try different keywords or check for typos
            </p>
          </div>
        )}

        {!loading && paginated.length > 0 && (
          <>
            <div className="grid grid-3">
              {paginated.map((product) => (
                <div
                  key={product.id}
                  className="result-card"
                  onClick={() => navigate(`/products/${product.category_id}`)}
                >
                  <span className="product-badge">{product.category_name}</span>
                  <div className="product-name" style={{ marginTop: "0.5rem" }}>
                    {product.p_name}
                  </div>
                  <p className="product-desc" style={{ marginTop: "0.4rem" }}>
                    {product.desc}
                  </p>
                  <div className="result-footer">
                    <span className="product-price">
                      ₹{Number(product.price).toLocaleString()}
                    </span>
                    {product.score && (
                      <span className="relevance-badge">
                        {product.score.toFixed(2)} score
                      </span>
                    )}
                  </div>
                </div>
              ))}
            </div>

            {totalPages > 1 && (
              <div className="pagination">
                <button
                  className="page-btn"
                  onClick={() => {
                    setCurrentPage((p) => p - 1);
                    window.scrollTo(0, 0);
                  }}
                  disabled={currentPage === 1}
                >
                  ← Previous
                </button>
                <span className="pagination-info">
                  Page {currentPage} of {totalPages}
                </span>
                <button
                  className="page-btn"
                  onClick={() => {
                    setCurrentPage((p) => p + 1);
                    window.scrollTo(0, 0);
                  }}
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