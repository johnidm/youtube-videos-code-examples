import { StrictMode } from "react";
import { createRoot } from "react-dom/client";

function Component() {

    return (
        <>
            <h1>React Hook Playground</h1>
        </>
    );
}

// 👇 Render the component you want to try
createRoot(document.getElementById("root")).render(
    <StrictMode>
        <Component />
    </StrictMode>
);