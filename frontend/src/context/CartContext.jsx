import { createContext, useState, useContext, useEffect } from 'react';

const CartContext = createContext();

export const useCart = () => useContext(CartContext);

export const CartProvider = ({ children }) => {
    const [cartItems, setCartItems] = useState(() => {
        const storedUser = localStorage.getItem('user');
        const user = storedUser ? JSON.parse(storedUser) : null;
        const customerId = user?.details?.customer_id;
        const key = customerId ? `cart_${customerId}` : 'cart_guest';
        
        const localData = localStorage.getItem(key);
        return localData ? JSON.parse(localData) : [];
    });

    const [currentCartKey, setCurrentCartKey] = useState(() => {
        const storedUser = localStorage.getItem('user');
        const user = storedUser ? JSON.parse(storedUser) : null;
        return user?.details?.customer_id ? `cart_${user.details.customer_id}` : 'cart_guest';
    });

    useEffect(() => {
        localStorage.setItem(currentCartKey, JSON.stringify(cartItems));
    }, [cartItems, currentCartKey]);

    const loadCart = () => {
        const storedUser = localStorage.getItem('user');
        const user = storedUser ? JSON.parse(storedUser) : null;
        const key = user?.details?.customer_id ? `cart_${user.details.customer_id}` : 'cart_guest';
        
        const localData = localStorage.getItem(key);
        setCartItems(localData ? JSON.parse(localData) : []);
        setCurrentCartKey(key);
    };

    // Fetch live product data (like stock) for items currently in cart
    useEffect(() => {
        const syncCartData = async () => {
            if (cartItems.length === 0) return;
            try {
                // Fetch all products (or you could fetch an array of IDs if backend supported it)
                const response = await fetch('http://localhost:5000/api/products');
                const products = await response.json();

                let updated = false;
                const newCartItems = [];
                
                for (const cartItem of cartItems) {
                    const liveProduct = products.find(p => p.item_id === cartItem.item_id);
                    if (liveProduct) {
                        let newItem = { ...cartItem, item_stock: liveProduct.item_stock, item_price: liveProduct.item_price };
                        
                        // Update stock and price
                        if (cartItem.item_stock !== liveProduct.item_stock || cartItem.item_price !== liveProduct.item_price) {
                            updated = true;
                        }
                        
                        newCartItems.push(newItem);
                    } else {
                         // Product no longer exists
                         updated = true;
                         alert(`Ah! Sorry, ${cartItem.item_name} is no longer available.`);
                    }
                }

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

    const reorderItems = (items) => {
        setCartItems(prevItems => {
            let nextItems = [...prevItems];
            items.forEach(newItem => {
                const existingIndex = nextItems.findIndex(item => item.item_id === newItem.item_id);
                if (existingIndex > -1) {
                    // Update quantity if item exists, but respect stock
                    const newQty = nextItems[existingIndex].quantity + newItem.quantity;
                    const stock = newItem.item_stock || 999;
                    nextItems[existingIndex].quantity = Math.min(newQty, stock);
                } else {
                    // Add new item, respect stock
                    const stock = newItem.item_stock || 999;
                    const finalQty = Math.min(newItem.quantity, stock);
                    nextItems.push({ ...newItem, quantity: finalQty });
                }
            });
            return nextItems;
        });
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
            loadCart,
            reorderItems,
            cartCount,
            cartTotal
        }}>
            {children}
        </CartContext.Provider>
    );
};
