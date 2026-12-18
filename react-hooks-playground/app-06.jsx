
import { StrictMode, useMemo, useState } from "react";
import { createRoot } from "react-dom/client";

const products = [
    { id: 1, name: "MacBook Pro", price: 2500 },
    { id: 2, name: "iPhone 16", price: 1200 },
    { id: 3, name: "iPad Air", price: 800 },
    { id: 4, name: "Mac Mini", price: 600 },
    { id: 5, name: "Apple Watch", price: 400 },
];

function Component() {
    // Stores the search input value.
    const [filter, setFilter] = useState("");

    // useMemo caches the filtered products.
    // The filtering logic runs again only when
    // products or filter changes.
    const visibleProducts = useMemo(() => {
        console.log("Filtering products...");

        return products.filter((product) =>
            product.name.toLowerCase().includes(filter.toLowerCase())
        );
    }, [filter]);

    return (
        <>
            <h1>React Hook Playground</h1>

            {/* Search input updates the filter state */}
            <input
                type="text"
                placeholder="Search products..."
                value={filter}
                onChange={(e) => setFilter(e.target.value)}
            />

            <h2>Products ({visibleProducts.length})</h2>

            {/* Display only the filtered products */}
            <ul>
                {visibleProducts.map((product) => (
                    <li key={product.id}>
                        {product.name} - ${product.price}
                    </li>
                ))}
            </ul>
        </>
    );
}

// 👇 Render the component you want to try
createRoot(document.getElementById("root")).render(
    <StrictMode>
        <Component />
    </StrictMode>
);
