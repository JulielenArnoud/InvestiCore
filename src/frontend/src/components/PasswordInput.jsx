import { useState } from "react";
import "./PasswordInput.css";

function EyeIcon() {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">
      <path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12Z" />
      <circle cx="12" cy="12" r="3" />
    </svg>
  );
}

function EyeOffIcon() {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">
      <path d="M10.6 5.1A10.7 10.7 0 0 1 12 5c6.5 0 10 7 10 7a17.6 17.6 0 0 1-3.2 4.2" />
      <path d="M6.6 6.6C3.7 8.4 2 12 2 12s3.5 7 10 7a9.7 9.7 0 0 0 5.4-1.6" />
      <path d="M9.9 9.9a3 3 0 0 0 4.2 4.2" />
      <path d="m2 2 20 20" />
    </svg>
  );
}

// Campo de senha com botão para mostrar ou ocultar o texto digitado.
// Recebe as mesmas props de um <input>; o "type" é controlado pelo componente.
export function PasswordInput({ className = "", ...inputProps }) {
  const [visible, setVisible] = useState(false);
  const [capsLockOn, setCapsLockOn] = useState(false);

  // O estado do Caps Lock só pode ser lido em eventos de teclado ou mouse.
  function updateCapsLock(event) {
    if (typeof event.getModifierState === "function") {
      setCapsLockOn(event.getModifierState("CapsLock"));
    }
  }

  return (
    <>
      <div className="password-input">
        <input
          {...inputProps}
          className={`password-input-field ${className}`.trim()}
          type={visible ? "text" : "password"}
          onKeyDown={(event) => {
            updateCapsLock(event);
            inputProps.onKeyDown?.(event);
          }}
          onKeyUp={(event) => {
            updateCapsLock(event);
            inputProps.onKeyUp?.(event);
          }}
          onMouseDown={(event) => {
            updateCapsLock(event);
            inputProps.onMouseDown?.(event);
          }}
          onBlur={(event) => {
            setCapsLockOn(false);
            inputProps.onBlur?.(event);
          }}
        />
        <button
          type="button"
          className="password-input-toggle"
          onClick={() => setVisible((current) => !current)}
          aria-label={visible ? "Ocultar senha" : "Mostrar senha"}
          aria-pressed={visible}
          aria-controls={inputProps.id}
        >
          {visible ? <EyeOffIcon /> : <EyeIcon />}
        </button>
      </div>

      {capsLockOn && (
        <p className="password-input-capslock" role="alert">
          Caps Lock está ativado.
        </p>
      )}
    </>
  );
}
