"""Dev launcher — starts backend + frontend."""
import subprocess, sys, time, requests


def wait_for_api(url, retries=20, delay=1.5):
    for i in range(retries):
        try:
            if requests.get(url, timeout=2).status_code == 200:
                print(f"✅ API ready at {url}")
                return True
        except Exception:
            pass
        print(f"  ⏳ Waiting for API ({i+1}/{retries})")
        time.sleep(delay)
    print("❌ API did not start in time.")
    return False


def main():
    print("\n🏙️  Starting City Guide...\n")

    backend = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "backend.main:app",
         "--host", "0.0.0.0", "--port", "8000", "--reload"],
    )

    if not wait_for_api("http://localhost:8000/health"):
        backend.terminate()
        sys.exit(1)

    frontend = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", "frontend/app.py",
         "--server.port", "8501"],
    )

    print("\n" + "=" * 50)
    print("  🌐 App  → http://localhost:8501")
    print("  📡 API  → http://localhost:8000")
    print("  📖 Docs → http://localhost:8000/docs")
    print("=" * 50 + "\n")

    try:
        backend.wait()
        frontend.wait()
    except KeyboardInterrupt:
        print("\n🛑 Shutting down...")
        backend.terminate()
        frontend.terminate()


if __name__ == "__main__":
    main()
