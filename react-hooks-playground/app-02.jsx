import { StrictMode, useEffect, useState } from "react";
import { createRoot } from "react-dom/client";


function Component() {
    const [userId, setUserId] = useState(1)
    const [data, setData] = useState(null);


    useEffect(() => {
        async function loadUser() {
            const response = await fetch(
                `https://jsonplaceholder.typicode.com/users/${userId}`
            );

            if (!response.ok) {
                throw new Error("User not found");
            }

            const user = await response.json();
            setData(user);
        }

        loadUser();
    }, [userId]);

    return (
        <>
            <label htmlFor="userId">User ID</label>
            <input
                id="userId"
                type="number"
                min="1"
                max="10"
                value={userId}
                onChange={(e) => setUserId(e.target.value)}
                placeholder="Enter user ID"
            />

            <div>
                <h1>{data?.name}</h1>
                <p>Username: {data?.username}</p>
                <p>Email: {data?.email}</p>
                <p>Website: {data?.website}</p>
            </div>

        </>
    );
}

// 👇 Render the component you want to try
createRoot(document.getElementById("root")).render(
    <StrictMode>
        <Component />
    </StrictMode>
);