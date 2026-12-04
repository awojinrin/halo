"""Score one served checkpoint for the checkpoint choice, in one server life: the general check in both thinking
modes, then val with thinking off. Run by modal_eval.sh, which serves the checkpoint and stops it once val's last
request returns:
  DECKFIX_SCRIPT=score_ckpt.py DECKFIX_SERVE_CKPT=<dir> DECKFIX_SERVED_NAME=<name> DECKFIX_MAX_NUM_SEQS=256 \\
    bash modal_eval.sh vllm-<name> [SEED]
"""
import os
import subprocess
import sys

route, seed = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "0"
asked = os.environ.pop("DECKFIX_ASKED", "")  # only the last step may tell modal_eval.sh the server is done


def run(args: list[str], **env: str) -> None:
    print("+", " ".join(args), flush=True)
    subprocess.run([sys.executable, *args], check=True, env={**os.environ, **env})


run(["general.py", "eval", f"{route}@{seed}", f"{route}-nothink@{seed}", "--concurrency", "256"])
run(["pilot.py", "eval", f"{route}-nothink@{seed}", "--split", "val", "--concurrency", "64"],
    **({"DECKFIX_ASKED": asked} if asked else {}))
