# codex_server

`codex_server` is a Codex skill for running the PGSVC project on a configured remote GPU server. It records the repeatable workflow for logging in, uploading local code, using the saved conda environment, launching long PGSVC experiments, and checking logs/artifacts.

## What It Does

- Connects to the configured server: `root@172.31.205.215 -p 30310`
- Uses the remote project path: `/Yangsijia/PGSVC-main-1`
- Uses the saved conda environment: `codex_PGSVC1`
- Uploads local PGSVC source without overwriting large datasets or experiment outputs
- Runs server-side preflight checks for CUDA, `gsplat`, and the Beauty dataset
- Starts and monitors long experiments such as `overfit -> encode -> decode`
- Provides a small SSH/SFTP helper script for remote command execution and file transfer

The skill does not store passwords. Codex should ask the user for the SSH password when needed.

## Installation

Copy this folder into your Codex skills directory:

```powershell
Copy-Item -Recurse . "$env:USERPROFILE\.codex\skills\codex_server"
```

Or clone it directly:

```powershell
git clone https://github.com/Aoki828/codex_server.git "$env:USERPROFILE\.codex\skills\codex_server"
```

Restart Codex or start a new session so the skill list refreshes.

## When To Use

Use this skill when asking Codex to:

- "用 PGSVC 服务器跑当前代码"
- "把本地 PGSVC 代码上传到服务器并运行"
- "继续服务器实验"
- "检查 PGSVC 服务器上的日志/GPU/结果"
- "使用 codex_PGSVC1 环境运行代码"

## Remote Environment

The configured remote environment is:

```bash
/opt/miniconda3/envs/codex_PGSVC1
```

Typical runtime prefix:

```bash
export PATH=/usr/local/cuda-11.8/bin:/opt/miniconda3/bin:$PATH
export CUDA_HOME=/usr/local/cuda-11.8
export TORCH_CUDA_ARCH_LIST="8.9"
conda run -n codex_PGSVC1 python server_preflight.py
```

The environment has been validated with:

- Python 3.9
- Torch `2.0.1+cu118`
- RTX 4090 CUDA available
- `gsplat import OK`
- Beauty YUV dataset readable

## Helper Script

`scripts/remote_exec.py` provides simple SSH/SFTP operations.

Install the local dependency if needed:

```powershell
python -m pip install paramiko
```

Run a remote command:

```powershell
$env:PGSVC_SERVER_PASSWORD="your-password"
python scripts\remote_exec.py --password-env PGSVC_SERVER_PASSWORD exec "cd /Yangsijia/PGSVC-main-1 && nvidia-smi"
```

Upload a file:

```powershell
python scripts\remote_exec.py --password-env PGSVC_SERVER_PASSWORD put --local C:\path\to\upload.zip --remote /Yangsijia/PGSVC-main-1/upload.zip
```

Download a file:

```powershell
python scripts\remote_exec.py --password-env PGSVC_SERVER_PASSWORD get --remote /Yangsijia/PGSVC-main-1/logs/pipeline_watch.log --local pipeline_watch.log
```

If `--password-env` is omitted or empty, the script prompts securely for the SSH password.

## Safety Notes

- Do not commit, paste, or store the SSH password.
- Do not upload local `DATASET/`, `checkpoints/`, `archives/`, `weekly_report_assets/`, `validation_vis/`, `__pycache__/`, `.pyc`, `.pyd`, or build outputs.
- Back up remote source before overwriting code.
- Prefer the saved `codex_PGSVC1` environment for future runs.
- Keep long runs under `nohup` with logs in `/Yangsijia/PGSVC-main-1/logs/`.

## Files

```text
SKILL.md                  Codex skill instructions
agents/openai.yaml        Codex UI metadata
scripts/remote_exec.py    SSH/SFTP helper for the configured server
README.md                 Public usage guide
```
