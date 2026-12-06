import { Link, useNavigate } from "react-router-dom";
import { useCart } from "../context/CartContext.jsx";
import { clearTokens, getAccessToken } from "../utils/auth.js";

function Navbar() {
  const { cartItems } = useCart();
  const navigate = useNavigate();

  const cartCount = cartItems.reduce((acc, item) => acc + item.quantity, 0);
  const isLoggedIn = !!getAccessToken();
  const handleLogout=() => {
    clearTokens();
    navigate('/login');
  };
  return (
    <nav className="fixed top-0 w-full bg-white shadow z-50 flex justify-between items-center px-8 py-4">
      <Link to="/" className="text-2xl font-bold">MyShop</Link>

      <div className="flex items-center gap-6">
        {/*Login/signup or Logout */}
        {!isLoggedIn ?(
          <>
          <Link to='/login' className="text-gray-800 hover:text-gray-600 font-medium">Login</Link>
          <Link to='/signup' className="text-gray-800 hover:text-gray-600 font-medium">Signup</Link>
          </>
        ):(
          <button onClick={handleLogout} className="text-gray-800 hover:text-gray-600 font-medium">Logout</button>
        )}
      </div>

      <Link to="/cart" className="relative">
        Cart
        {cartCount > 0 && (
          <span className="ml-1 bg-red-500 text-white text-xs px-2 py-0.5 rounded-full">
            {cartCount}
          </span>
        )}
      </Link>
    </nav>
  );
}

export default Navbar;