import os
import subprocess
import sys
import threading
import time
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent
BACKEND_DIR = ROOT_DIR / "src" / "backend"
FRONTEND_DIR = ROOT_DIR / "src" / "frontend"


def forward_output(process):
    for line in process.stdout:
        print(line, end="", flush=True)


def start_process(command, working_directory, own_console=False):
    process_options = {
        "cwd": working_directory,
    }

    # No Windows, cada serviço ganha um grupo de processos próprio: o Ctrl+C do
    # terminal não é repassado direto a eles e o encerramento fica com stop_process.
    if sys.platform == "win32":
        process_options["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP

        # O uvicorn --reload reinicia o servidor no Windows enviando um Ctrl+C para
        # todo o console. Com um console próprio (sem janela), esse sinal não chega
        # ao dev.py; a saída do serviço é repassada para este terminal.
        if own_console:
            process_options["creationflags"] |= subprocess.CREATE_NO_WINDOW
            process_options.update(
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                env={**os.environ, "PYTHONUNBUFFERED": "1", "PYTHONIOENCODING": "utf-8"},
            )

    process = subprocess.Popen(
        command,
        **process_options,
    )

    if process.stdout is not None:
        threading.Thread(target=forward_output, args=(process,), daemon=True).start()

    return process


def stop_process(process):
    if process.poll() is not None:
        return

    # taskkill /T encerra também os processos filhos (o uvicorn com --reload e o
    # npm abrem subprocessos que sobrariam com um terminate simples).
    if sys.platform == "win32":
        subprocess.run(
            [
                "taskkill",
                "/F",
                "/T",
                "/PID",
                str(process.pid),
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    else:
        process.terminate()


def main():
    processes = []

    try:
        print("Starting InvestiCore backend...")

        backend_process = start_process(
            [
                "uv",
                "run",
                "uvicorn",
                "app.main:app",
                "--reload",
            ],
            BACKEND_DIR,
            own_console=True,
        )

        processes.append(backend_process)

        print("Starting InvestiCore frontend...")

        npm_command = "npm.cmd" if sys.platform == "win32" else "npm"

        frontend_process = start_process(
            [
                npm_command,
                "run",
                "dev",
            ],
            FRONTEND_DIR,
        )

        processes.append(frontend_process)

        print()
        print("InvestiCore development environment started.")
        print("Press Ctrl+C to stop all services.")
        print()

        while True:
            for process in processes:
                if process.poll() is not None:
                    raise RuntimeError(
                        "One of the development services stopped unexpectedly."
                    )

            time.sleep(1)

    except KeyboardInterrupt:
        print()
        print("Stopping InvestiCore...")

    except RuntimeError as runtime_error:
        print(runtime_error)

    finally:
        for process in processes:
            stop_process(process)

        print("InvestiCore stopped.")


if __name__ == "__main__":
    main()