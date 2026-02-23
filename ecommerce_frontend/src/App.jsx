import { BrowserRouter as Router, Routes, Route } from "react-router-dom";
import Categories from "./Categories";
import Products from "./Products";
import Login from "./Login";
import Signup from "./Signup";
import SearchResults from "./SearchResults";
import AllProducts from "./AllProducts";

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<Login />} />
        <Route path="/login" element={<Login />} />
        <Route path="/signup" element={<Signup />} />
        <Route path="/categories" element={<Categories />} />
        <Route path="/products/:categoryId" element={<Products />} />
        <Route path="/search" element={<SearchResults />} />
        <Route path="/all-products" element={<AllProducts />} />
      </Routes>
    </Router>
  );
}

export default App;