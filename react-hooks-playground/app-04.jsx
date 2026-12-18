import { useRef, StrictMode } from "react";
import { createRoot } from "react-dom/client";

function SearchBox() {
  const inputRef = useRef(null);
 
  const focusInput = () => inputRef.current.focus();
 
  return (
    <>
      <input ref={inputRef} />
      <button onClick={focusInput}>Focus</button>
    </>
  );
}

// 👇 Render the component you want to try
createRoot(document.getElementById("root")).render(
    <StrictMode>
        <SearchBox />
    </StrictMode>
);
