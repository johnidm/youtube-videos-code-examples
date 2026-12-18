
import { StrictMode, createContext, useContext, useState } from "react";
import { createRoot } from "react-dom/client";

const ThemeContext = createContext("light");

function Component() {
    const [theme, setTheme] = useState("light");

    return (
        <ThemeContext value={theme}>
            <h1>React Hook Playground</h1>

            <Toolbar />

            <button
                onClick={() =>
                    setTheme(theme === "light" ? "dark" : "light")
                }
            >
                Toggle theme
            </button>
        </ThemeContext>
    );
}

function Toolbar() {
    return <Button />;
}

function Button() {
    const theme = useContext(ThemeContext);

    return (
        <h2>
            Current theme: {theme}
        </h2>
    );
}

// 👇 Render the component you want to try
createRoot(document.getElementById("root")).render(
    <StrictMode>
        <Component />
    </StrictMode>
);