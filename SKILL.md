---
name: pgsvc-server-runner
description: Log in to the configured PGSVC remote GPU server, upload local PGSVC code from Windows to the server, activate the saved conda environment, run overfit/encode/decode or other PGSVC commands, and inspect logs/artifacts. Use when the user asks to run PGSVC code on the server, continue/check the remote experiment, upload the current local project to the server, preserve or use the codex_PGSVC1 environment, or troubleshoot this specific server workflow. If credentials are needed, ask the user for the SSH password instead of guessing or storing it.
---

# PGSVC Server Runner

## Server Facts

- SSH: `root@172.31.205.215 -p 30310`
- Ask the user for the SSH password when needed. Do not save it in files, skill text, logs, or shell history.
- Remote project: `/Yangsijia/PGSVC-main-1`
- Remote dataset: `/Yangsijia/PGSVC-main-1/DATASET/Beauty_1920x1080_120fps_420_8bit_YUV_RAW/Beauty_1920x1080_120fps_420_8bit_YUV.yuv`
- Saved conda environment: `/opt/miniconda3/envs/codex_PGSVC1`
- Preferred runtime prefix:

```bash
export PATH=/usr/local/cuda-11.8/bin:/opt/miniconda3/bin:$PATH
export CUDA_HOME=/usr/local/cuda-11.8
export TORCH_CUDA_ARCH_LIST="8.9"
conda run -n codex_PGSVC1 python ...
```

The older `gaussian_splatting` environment can import dependencies but fails on RTX 4090 with `nvrtc: error: invalid value for --gpu-architecture`; prefer `codex_PGSVC1`.

## Quick Workflow

1. Connect with SSH/SFTP using `root`, host `172.31.205.215`, port `30310`.
2. If authentication fails, ask the user for the current SSH password.
3. Use `scripts/remote_exec.py` for repeatable SSH/SFTP actions when useful.
4. Before overwriting remote code, make a source backup that excludes `DATASET/`, `checkpoints/`, logs, and uploaded zips.
5. Upload only source files and scripts from the local project. Do not upload local `DATASET/`, `checkpoints/`, `archives/`, `weekly_report_assets/`, `validation_vis/`, `__pycache__/`, `.pyc`, `.pyd`, or build outputs.
6. Run `server_preflight.py` or an equivalent check before long experiments.
7. Start long experiments with `nohup` and log files under `/Yangsijia/PGSVC-main-1/logs/`.
8. Check `nvidia-smi`, process IDs, and logs after launch.

## Common Commands

Preflight:

```bash
cd /Yangsijia/PGSVC-main-1
export PATH=/usr/local/cuda-11.8/bin:/opt/miniconda3/bin:$PATH
export CUDA_HOME=/usr/local/cuda-11.8
export TORCH_CUDA_ARCH_LIST="8.9"
conda run -n codex_PGSVC1 python server_preflight.py
```

Start full overfit:

```bash
cd /Yangsijia/PGSVC-main-1
mkdir -p logs
nohup conda run -n codex_PGSVC1 python -u train_PGSVC_overfitting.py \
  --dataset DATASET/Beauty_1920x1080_120fps_420_8bit_YUV_RAW/Beauty_1920x1080_120fps_420_8bit_YUV.yuv \
  --data_name Beauty \
  --num_points 12000 \
  --layer_number 3 \
  --video_length 50 \
  --iterations 50000 \
  --savdir PGSVC_overfit_result \
  --savdir_m PGSVC_overfit_model \
  --training_strategy sequential \
  --is_downsample \
  --is_GSP --is_GSA \
  --save_video \
  --width 1920 --height 1080 \
  > logs/01_overfit_full.log 2>&1 &
echo $! > logs/01_overfit_full.pid
```

Monitor:

```bash
cd /Yangsijia/PGSVC-main-1
ps -p $(cat logs/01_overfit_full.pid) -o pid,stat,etime,%cpu,%mem,cmd
nvidia-smi
tail -f logs/01_overfit_full.log
grep -aE "Traceback|CUDA out of memory|No such file|Error|Exception|invalid value for --gpu-architecture" logs/*.log
```

## Upload Pattern

When uploading a local project revision, create a zip from the current project with these inclusions:

- top-level `*.py`
- `tools/`
- `img/`
- `gsplat/` source, excluding `build/`, `*.egg-info`, `__pycache__`, `.pyc`, `.pyd`
- `README.md`, `reqirements.txt`, server helper scripts if present

Then upload to `/Yangsijia/PGSVC-main-1/`, unzip with overwrite, and preserve remote `DATASET/`.

Use `remote_exec.py` for simple upload/command execution:

```powershell
python C:\Users\borui\.codex\skills\pgsvc-server-runner\scripts\remote_exec.py exec --password-env PGSVC_SERVER_PASSWORD "cd /Yangsijia/PGSVC-main-1 && pwd && nvidia-smi"
python C:\Users\borui\.codex\skills\pgsvc-server-runner\scripts\remote_exec.py put --local C:\path\to\upload.zip --remote /Yangsijia/PGSVC-main-1/upload.zip
```

If `PGSVC_SERVER_PASSWORD` is not set, the script prompts for the password.

## Environment Notes

- `codex_PGSVC1` was cloned from the configured `saga` environment after installing missing dependencies and compiling `gsplat`.
- Verified stack: Python 3.9, Torch `2.0.1+cu118`, CUDA available, RTX 4090, `gsplat import OK`, dataset readable.
- If package installation needs internet and pip fails with connection refused, the server may need SZU `portal` authentication. Ask the user for the network account/password only when explicitly needed; otherwise prefer the saved `codex_PGSVC1` environment.
