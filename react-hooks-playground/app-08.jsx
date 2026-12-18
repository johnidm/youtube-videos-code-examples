
import { StrictMode, useReducer } from "react";
import { createRoot } from "react-dom/client";

// Reducer function handles state updates based on dispatched actions.
function reducer(state, action) {
    switch (action.type) {
        case "increment":
            return { count: state.count + 1 };

        case "decrement":
            return { count: state.count - 1 };

        case "reset":
            return { count: 0 };

        default:
            throw new Error(`Unknown action: ${action.type}`);
    }
}

function Component() {
    // useReducer returns the current state and a dispatch function.
    // The reducer determines how each action updates the state.
    const [state, dispatch] = useReducer(reducer, { count: 0 });

    return (
        <>
            <h1>React Hook Playground</h1>

            {/* Display the current counter value */}
            <h2>Counter: {state.count}</h2>

            {/* Dispatch an increment action */}
            <button onClick={() => dispatch({ type: "increment" })}>
                Increment (+)
            </button>

            {/* Dispatch a decrement action */}
            <button onClick={() => dispatch({ type: "decrement" })}>
                Decrement (-)
            </button>

            {/* Dispatch a reset action */}
            <button onClick={() => dispatch({ type: "reset" })}>
                Reset
            </button>
        </>
    );
}

// 👇 Render the component you want to try
createRoot(document.getElementById("root")).render(
    <StrictMode>
        <Component />
    </StrictMode>
);
