import { createContext, useState, useContext, useEffect } from 'react';

const CartContext = createContext();

export const useCart = () => useContext(CartContext);

export const CartProvider = ({ children }) => {
    const [cartItems, setCartItems] = useState(() => {
        const localData = localStorage.getItem('cart');
        return localData ? JSON.parse(localData) : [];
    });

    useEffect(() => {
        localStorage.setItem('cart', JSON.stringify(cartItems));
    }, [cartItems]);

    // Fetch live product data (like stock) for items currently in cart
    useEffect(() => {
        const syncCartData = async () => {
            if (cartItems.length === 0) return;
            try {
                // Fetch all products (or you could fetch an array of IDs if backend supported it)
                const response = await fetch('http://localhost:5000/api/products');
                const products = await response.json();

                let updated = false;
                const newCartItems = cartItems.map(cartItem => {
                    const liveProduct = products.find(p => p.item_id === cartItem.item_id);
                    if (liveProduct) {
                        // If stock has changed, update it so our components can react
                        if (cartItem.item_stock !== liveProduct.item_stock || cartItem.item_price !== liveProduct.item_price) {
                            updated = true;
                            return { ...cartItem, item_stock: liveProduct.item_stock, item_price: liveProduct.item_price };
                        }
                    }
                    return cartItem;
                });

                if (updated) {
                    setCartItems(newCartItems); // This will then trigger the localStorage save
                }
            } catch (err) {
                console.error("Failed to sync cart data", err);
            }
        };

        syncCartData();
        // We only want to run this once on mount, or maybe when the tab gains focus.
        // For simplicity, we just run on mount to catch changes that happened while away.
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, []);

    const addToCart = (product, quantity = 1) => {
        setCartItems(prevItems => {
            const existingItem = prevItems.find(item => item.item_id === product.item_id);
            if (existingItem) {
                const newQuantity = existingItem.quantity + quantity;
                if (product.item_stock !== undefined && newQuantity > product.item_stock) {
                    alert(`Sorry, you cannot add more than ${product.item_stock} units of this item. You already have ${existingItem.quantity} in your cart.`);
                    return prevItems;
                }
                return prevItems.map(item =>
                    item.item_id === product.item_id
                        ? { ...item, quantity: newQuantity }
                        : item
                );
            }
            if (product.item_stock !== undefined && quantity > product.item_stock) {
                alert(`Sorry, only ${product.item_stock} units available.`);
                return prevItems;
            }
            return [...prevItems, { ...product, quantity }];
        });
    };

    const removeFromCart = (productId) => {
        setCartItems(prevItems => prevItems.filter(item => item.item_id !== productId));
    };

    const updateQuantity = (productId, newQuantity) => {
        if (newQuantity < 1) return;
        setCartItems(prevItems =>
            prevItems.map(item => {
                if (item.item_id === productId) {
                    if (item.item_stock !== undefined && newQuantity > item.item_stock) {
                        return item; // Max quantity reached, optionally alert here but UI should ideally handle disabled button
                    }
                    return { ...item, quantity: newQuantity };
                }
                return item;
            })
        );
    };

    const clearCart = () => {
        setCartItems([]);
    };

    const cartCount = cartItems.reduce((acc, item) => acc + item.quantity, 0);
    const cartTotal = cartItems.reduce((acc, item) => acc + (item.item_price * item.quantity), 0);

    return (
        <CartContext.Provider value={{
            cartItems,
            addToCart,
            removeFromCart,
            updateQuantity,
            clearCart,
            cartCount,
            cartTotal
        }}>
            {children}
        </CartContext.Provider>
    );
};
