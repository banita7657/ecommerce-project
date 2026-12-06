import { createContext, useContext, useState, useEffect } from "react";
import {authFetch, getAccessToken } from "../utils/auth";


const CartContext = createContext();
const BASEURL = import.meta.env.VITE_DJANGO_BASE_URL;

export const CartProvider = ({ children }) => {
  const [cartItems, setCartItems] = useState([]);
  const [total, setTotal] = useState(0);

  // Fetch cart from backend
  const fetchCart = async () => {
    try {
      const res = await authFetch(`${BASEURL}/api/cart/`);
      const data = await res.json();
      setCartItems(data.items || []);
      setTotal(Number(data.total) || 0);
    } catch (error) {
      console.error("Error fetching cart:", error);
    }
  };

  useEffect(() => {
    fetchCart();
  }, []);

  
  // Add product to cart
  const addToCart = async (product) => {
  console.log("PRODUCT RECEIVED:", product);
  try {
      const res = await authFetch(`${BASEURL}/api/cart/add/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ product_id: product.id }),
      });
      if (!res.ok) throw new Error(`Add failed: ${res.status}`);
      await fetchCart();
    } catch (error) {
      console.error("Error adding to cart:", error);
    }
  };

  // Remove product from cart
  const removeFromCart = async (itemId) => {
    try {
      const res = await authFetch(`${BASEURL}/api/cart/remove/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ item_id: itemId }),
      });
      if (!res.ok) throw new Error(`Remove failed: ${res.status}`);
      await fetchCart();
    } catch (error) {
      console.error("Error removing from cart:", error);
    }
  };

  // Update quantity
  const updateQuantity = async (itemId, quantity) => {
    if (quantity < 1) {
      await removeFromCart(itemId);
      return;
    }
    try {
      const res = await authFetch(`${BASEURL}/api/cart/update/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ item_id: itemId, quantity }),
      });
      if (!res.ok) throw new Error(`Update failed: ${res.status}`);
      await fetchCart();
    } catch (error) {
      console.error("Error updating quantity:", error);
    }
  };


  const clearCart =() =>{
    setCartItems([]);
    setTotal(0);
  }





  return (
    <CartContext.Provider
      value={{ cartItems, total, addToCart, fetchCart, removeFromCart, updateQuantity, clearCart }}
    >
      {children}
    </CartContext.Provider>
  );
};

export const useCart = () => useContext(CartContext);




