
import { StrictMode, memo, useCallback, useState } from "react";
import { createRoot } from "react-dom/client";

// memo prevents unnecessary re-renders when props haven't changed.
const List = memo(function List({ items, onSelect }) {
    console.log("List rendered");

    return (
        <ul>
            {items.map((item) => (
                <li key={item.id}>
                    {item.name}
                    {" "}
                    <button onClick={() => onSelect(item.id)}>
                        Select
                    </button>
                </li>
            ))}
        </ul>
    );
});

function Component() {
    const [count, setCount] = useState(0);

    // Sample data passed to the child component.
    const items = [
        { id: 1, name: "MacBook Pro" },
        { id: 2, name: "iPhone 16" },
        { id: 3, name: "iPad Air" },
    ];

    // useCallback memoizes the function reference.
    // The same function instance is reused between renders
    // because the dependency array is empty.
    const handleSelect = useCallback((id) => {
        console.log("Selected product:", id);
        alert(id);
    }, []);

    return (
        <>
            <h1>React Hook Playground</h1>

            {/* Updating state triggers a parent re-render */}
            <p>Counter: {count}</p>

            <button onClick={() => setCount(count + 1)}>
                Update Counter
            </button>

            <h2>Products</h2>

            {/* Pass the memoized callback to the child */}
            <List
                items={items}
                onSelect={handleSelect}
            />
        </>
    );
}

// 👇 Render the component you want to try
createRoot(document.getElementById("root")).render(
    <StrictMode>
        <Component />
    </StrictMode>
);
