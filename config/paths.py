from pathlib import Path
import re

# static paths
data_dir = Path("./data")
zip_code_path = data_dir / "zip_code.csv"
calendar_path = data_dir / "business_calendar.csv"

logs_dir = Path("./logs")
runs_dirs = {
    "BRONZE": (data_dir / "bronze_runs"),
    "SILVER": (data_dir / "silver_runs"),
    "GOLD"  : (data_dir / "gold_runs"),
}

# run paths
def get_last_run_n(run_group):
    # extract N from all files of format RUN_GROUP_NN
    rx_run_number = re.compile(r"^" + run_group + r"_(\d+)$")

    runs = (path.name for path in runs_dirs[run_group].iterdir())
    runs = (rx_run_number.match(name) for name in runs)
    runs = (int(match[1]) for match in runs if match)

    # return largest NN
    return max(runs, default=0)

def init_run(run_group, run_n=None):
    # make runs dir if does not exist
    runs_dir = runs_dirs[run_group]
    runs_dir.mkdir(parents=True, exist_ok=True)

    # find next run if no run number given
    if run_n is None:
        run_n = get_last_run_n(run_group) + 1
    
    # create run directory if does not exist
    run_name = f"{run_group}_{run_n:02d}"
    run_path = runs_dir / run_name
    run_path.mkdir(parents=True, exist_ok=True)

    # create log file if does not exist
    log_path = logs_dir / f"{run_group}.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.touch()
 
    return run_name, run_path, log_path

def get_run(run_group, run_n=None):
    # return None if runs dir does not exist
    runs_dir = runs_dirs[run_group]

    if not runs_dir.exists():
        return None, None

    # find last run if no run number given
    if run_n is None:
        run_n = get_last_run_n(run_group)

    # 
    run_name = f"{run_group}_{run_n:02d}"
    run_path = runs_dir / run_name

    if run_path.exists():
        return run_name, run_path
    else:
        return None, None