
import { StrictMode, useState, useTransition } from "react";
import { createRoot } from "react-dom/client";

// Sample data with several products.
const allItems = [
    "MacBook Pro",
    "MacBook Air",
    "iPhone 16",
    "iPhone 16 Pro",
    "iPad Air",
    "iPad Pro",
    "Apple Watch",
    "AirPods Pro",
    "Apple TV",
    "Mac Mini",
];

function Component() {
    // Stores the search input value.
    const [query, setQuery] = useState("");

    // Stores the filtered results.
    const [list, setList] = useState(allItems);

    // useTransition allows React to mark some updates as non-urgent.
    // isPending indicates whether a transition is in progress.
    const [isPending, startTransition] = useTransition();

    function handleChange(e) {
        const value = e.target.value;

        // Urgent update: keep the input responsive.
        setQuery(value);

        // Non-urgent update: React can prioritize other updates.
        startTransition(() => {
            setList(
                allItems.filter((item) =>
                    item.toLowerCase().includes(value.toLowerCase())
                )
            );
        });
    }

    return (
        <>
            <h1>React Hook Playground</h1>

            <h2>Product Search</h2>

            {/* Input updates immediately without waiting for the list */}
            <input
                type="text"
                placeholder="Search products..."
                value={query}
                onChange={handleChange}
            />

            {/* Display a pending indicator during the transition */}
            {isPending && <p>Updating results...</p>}

            {/* Display the filtered products */}
            <ul>
                {list.map((item) => (
                    <li key={item}>{item}</li>
                ))}
            </ul>

            {/* Display the number of matching products */}
            <p>Results: {list.length}</p>
        </>
    );
}

// 👇 Render the component you want to try
createRoot(document.getElementById("root")).render(
    <StrictMode>
        <Component />
    </StrictMode>
);
