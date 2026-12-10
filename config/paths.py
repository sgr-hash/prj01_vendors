from pathlib import Path

# static paths
runs_dir = Path(".")
logs_dir = Path("./logs")

# group paths
run_path = None
log_path = None

def init_run(subdir, prefix, run_n=None):
    global run_name, run_path, log_path

    runs_subdir = runs_dir / subdir
    runs_subdir.mkdir(parents=True, exist_ok=True)

    if run_n is None:
        run_n = sum(1 for _ in runs_subdir.iterdir())
    
    run_name = f"{prefix}{run_n:02d}"

    run_path = runs_subdir / run_name
    run_path.mkdir(parents=True, exist_ok=True)

    log_path = logs_dir / f"{subdir}.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.touch()
 
    return f"{subdir}/{run_name}"