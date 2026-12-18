import { StrictMode, useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";

function Component() {
    // useRef stores a mutable value between renders.
    // Updating .current does NOT trigger a re-render.
    const renderCount = useRef(0);

    // useState stores values that trigger a re-render when updated.
    const [count, setCount] = useState(0);

    // Runs after every render to update the render counter.
    useEffect(() => {
        renderCount.current += 1;
    });

    return (
        <>
            <h1>React Hook Playground</h1>

            {/* Display the current state value */}
            <p>State count: {count}</p>

            {/* Display the ref value */}
            <p>Render count: {renderCount.current}</p>

            {/* Updating state triggers a re-render */}
            <button onClick={() => setCount(count + 1)}>
                Update State
            </button>

            {/* Updating ref does not trigger a re-render */}
            <button onClick={() => renderCount.current += 1}>
                Update Ref
            </button>
        </>
    );
}

// Render the component you want to try
createRoot(document.getElementById("root")).render(
    <StrictMode>
        <Component />
    </StrictMode>
);