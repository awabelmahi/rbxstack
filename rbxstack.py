"""Source checkout entry point. Installed agents use studio/rbxstack.py."""
import subprocess
import sys
from studio.rbxstack import check_review, load, main, scaffold, install, skills

if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
