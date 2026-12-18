
import { StrictMode, useSyncExternalStore } from "react";
import { createRoot } from "react-dom/client";

// Subscribe to browser online/offline events.
// React calls this function to register the listener.
function subscribe(callback) {
    window.addEventListener("online", callback);
    window.addEventListener("offline", callback);

    // Return a cleanup function to remove the listeners.
    return () => {
        window.removeEventListener("online", callback);
        window.removeEventListener("offline", callback);
    };
}

// Read the current network status from the browser.
function getSnapshot() {
    return navigator.onLine;
}

// Custom hook to expose the browser's online status.
function useOnlineStatus() {
    return useSyncExternalStore(
        subscribe,
        getSnapshot,          // Snapshot for the client.
        () => true             // Fallback snapshot for server rendering.
    );
}

function Component() {
    // Subscribe to the external browser network state.
    const isOnline = useOnlineStatus();

    return (
        <>
            <h1>React Hook Playground</h1>

            <h2>Network Status</h2>

            {/* Display the current connection status */}
            <p>
                {isOnline ? "✅ Online" : "❌ Offline"}
            </p>

            <p>
                {isOnline
                    ? "Your browser is connected to the network."
                    : "Your browser is currently offline."}
            </p>
        </>
    );
}

// 👇 Render the component you want to try
createRoot(document.getElementById("root")).render(
    <StrictMode>
        <Component />
    </StrictMode>
);
