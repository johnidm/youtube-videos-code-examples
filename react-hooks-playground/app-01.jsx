import { StrictMode, useEffect, useState } from "react";
import { createRoot } from "react-dom/client";

// 👇 Paste an example from the article here
function Counter() {
    const [count, setCount] = useState(0);

    // I can use a fucntion (lazy loading) or a useEfect (when I want to request an API )
    const [items, setItems] = useState([2, 4, 5, 6])

    useEffect(() => {
        setItems([
            10, 122, 44
        ]);

    }, []); // empty deps = runs once on mount

    return (
        <>
            <button onClick={() => setCount(prev => prev + 1)}>
                Clicked {count} times
            </button>

            <ul>
                {items.map((item) => (
                    <li key={item}>{item}</li>
                ))}
            </ul>
        </>
    );
}

// 👇 Render the component you want to try
createRoot(document.getElementById("root")).render(
    <StrictMode>
        <Counter />
    </StrictMode>
);